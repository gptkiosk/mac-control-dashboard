"""mac-control API: FastAPI entry point.

Phase 1: health endpoint, security headers, and serving the built Vue app.
Phase 2: SQLite storage with migrations at startup, the background collector
(macmon, launchd, Tailscale, updates), and the metrics/services/release APIs.
Later phases add the task board (Phase 3) and Google sign-in (Phase 4).
"""

from __future__ import annotations

import logging
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from urllib.parse import urlencode
from auth import AuthService, PUBLIC
from routes import authentication, operations, projects as project_routes, tool_installs, roles
from routes import keys as key_routes
from routes import media as media_routes
from routes import project_types as project_type_routes
from github_read import GithubReader
from github_config import GithubConfigStore
from github_actions import GithubActionGuard
from routes import github_actions as github_action_routes
from routes import bug_reports as bug_report_routes
from routes import issue_tasks as issue_task_routes
from bug_intake import BugIntakeService
from routes import limits as limit_routes
from routes import failures as failure_routes
from routes import maintenance as maintenance_routes
from routes import standards as standards_routes
from routes import host_readiness as host_readiness_routes
from routes import models as models_routes
from routes import route_policy as route_policy_routes
from routes import coordinator as coordinator_routes
from routes import telemetry as telemetry_routes
from alerts import AlertMonitor, HermesSender
from agent_access import AgentAccessService
from operator_boundary import OperatorBoundary
from routes import agent_tools
from routes import profiles as profile_routes, project_bridge
from project_delivery import ProjectMessenger
from report_storage import ReportStorage
from ops_collectors import OpsCollectors

import guard
from collector import Collector
from dispatcher import Dispatcher
from db import make_engine, make_session_factory
from migrate import upgrade_to_head
from routes import billing as billing_routes, chat, health, mcp as mcp_routes, metrics, release, services, system, tasks
from routes import updates
from routes import pipeline_packs as pipeline_packs_routes
from settings import get_settings
from spa import mount_spa
from version import __version__

logger = logging.getLogger("mac_control.api")

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "same-origin",
    "X-Frame-Options": "DENY",
    "Cross-Origin-Opener-Policy": "same-origin",
}


def create_app() -> FastAPI:
    settings = get_settings()
    settings.data_dir.mkdir(mode=0o700, parents=True, exist_ok=True)

    engine = make_engine(settings.db_path)
    upgrade_to_head(engine)
    sessions = make_session_factory(engine)
    with sessions() as s:
        import route_policy   # write the first app route policy once, replacing the retired free-only setting (route_policy.default_app)
        saved = route_policy.ensure_saved(s, settings)
        # Settings → Default AI moved into AI & models: carry a changed choice over once (route_policy.adopt_default_ai).
        if route_policy.adopt_default_ai(s, settings) or saved:
            s.commit()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        github_stop = asyncio.Event()
        github_task = None
        # A missing, disabled, or incomplete configuration starts no gh process and no poller.
        if app.state.github.config() is not None:
            github_task = asyncio.create_task(app.state.github.poll(github_stop))
        app.state.github_poll_stop = github_stop
        app.state.github_poll_task = github_task
        intake_stop = asyncio.Event()

        async def intake_loop():
            # Runs only when the operator turned intake on; a switch flipped later is picked up on the next pass.
            while not intake_stop.is_set():
                try:
                    if app.state.bug_intake.enabled():
                        await asyncio.to_thread(app.state.bug_intake.poll)
                except Exception:   # noqa: BLE001 - a failed pass never stops the app
                    pass
                try:
                    await asyncio.wait_for(intake_stop.wait(), timeout=get_settings().bug_intake_poll_seconds)
                except asyncio.TimeoutError:
                    pass
        intake_task = asyncio.create_task(intake_loop()) if settings.collector_enabled else None
        collector = None
        if settings.collector_enabled:
            collector = Collector(
                sessions,
                macmon_path=settings.macmon_path,
                tailscale_path=settings.tailscale_path,
                disk_path=settings.disk_path,
                service_prefixes=tuple(settings.service_prefixes),
                sample_interval_s=settings.sample_interval_s,
            )
            collector.agent_binaries = {
                "openclaw": settings.openclaw_path, "hermes": settings.hermes_path,
                "codex": settings.codex_path, "claude": settings.claude_path, "grok": settings.grok_path, "agy": settings.agy_path,
            }
            collector.start()
        app.state.collector = collector
        dispatcher = None
        if settings.dispatcher_enabled:
            dispatcher = Dispatcher(sessions, settings)
            dispatcher.start()
        app.state.dispatcher = dispatcher
        if settings.dispatcher_enabled:
            try:
                import media_generate
                media_generate.recover(settings, sessions)          # finish media generations that were in flight when MCD last stopped
            except Exception:
                logging.getLogger(__name__).exception('media recovery failed to start')
        if settings.dispatcher_enabled:
            app.state.project_messenger.start()
        app.state.alerts.start()
        ops_stop = asyncio.Event()
        ops_task = None
        if settings.ops_collectors_enabled:
            ops_task = asyncio.create_task(app.state.ops_collectors.loop(ops_stop))
        try:
            yield
        finally:
            ops_stop.set()
            if ops_task:
                await ops_task
            app.state.github_poll_stop.set()
            if app.state.github_poll_task:
                await app.state.github_poll_task
            intake_stop.set()
            if intake_task:
                await intake_task
            await app.state.project_messenger.stop()
            await app.state.alerts.stop()
            if dispatcher:
                await dispatcher.stop()
            if collector:
                await collector.stop()
            engine.dispose()

    app = FastAPI(
        title="mac-control", version=__version__, docs_url=None, redoc_url=None, lifespan=lifespan
    )
    alert_origin=next((o for o in settings.auth_origins if o.startswith('https:')),settings.auth_origins[0])
    app.state.alerts = AlertMonitor(sessions, settings.alerts_path, HermesSender(settings.hermes_path),origin=alert_origin)
    app.state.project_messenger = ProjectMessenger(sessions, settings)
    app.state.github_config = GithubConfigStore(settings.data_dir)
    app.state.github = GithubReader(settings.gh_path, app.state.github_config)
    app.state.github_actions = GithubActionGuard(settings.data_dir, app.state.github, enabled=settings.github_writes_enabled)
    app.state.github_poll_stop = None
    app.state.github_poll_task = None
    app.state.bug_intake = BugIntakeService(sessions, app.state.github, get_settings)
    app.state.reports = ReportStorage(settings)
    def _ops_root():
        reader = app.state.reports.reader()
        return reader.roots.get("ops") if reader else None
    def _hermes_root():
        reader = app.state.reports.reader()
        return reader.roots.get("hermes") if reader else None
    app.state.ops_collectors = OpsCollectors(settings, sessions, _ops_root, hermes_root_provider=_hermes_root)
    app.state.auth = AuthService(settings, sessions)
    app.state.agent_access = AgentAccessService(settings, sessions)
    app.state.operator_boundary = OperatorBoundary(settings, sessions)
    app.state.engine = engine
    app.state.sessions = sessions
    app.state.collector = None
    app.state.dispatcher = None
    guard_ports = (settings.port, settings.dev_port)
    extra_hosts = set(settings.allowed_hosts_extra)

    @app.middleware("http")
    async def request_guard(request: Request, call_next):
        if request.headers.get("host", "") in extra_hosts:
            reason = None if request.method in guard.SAFE_METHODS or request.headers.get(guard.GUARD_HEADER) == "1" else "missing X-Mac-Control header"
        else:
            reason = guard.check(request, guard_ports, settings.auth_origins if settings.auth_enabled else ())
        if reason:
            return guard.refusal(reason)
        # Before any credential: an agent process is refused whatever cookie or token it holds.
        refused = await asyncio.to_thread(app.state.operator_boundary.refusal, request)
        if refused:
            return refused
        if request.url.path == '/api/hermes-projects':
            try:
                project_bridge.authorize(request)
                request.state.project_bridge = True
            except HTTPException as exc:
                return JSONResponse({'detail': exc.detail}, status_code=exc.status_code)
        elif request.headers.get("authorization"):
            try:
                request.state.agent_grant = app.state.agent_access.authorize(request)
            except HTTPException as exc:
                return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)
        elif settings.auth_enabled:
            # Only bootstrap/login/static assets are public; all data and actions require a session.
            if request.url.path not in PUBLIC and not request.url.path.startswith("/assets/"):
                try:
                    user = app.state.auth.current(request)
                except Exception:
                    return JSONResponse({"detail": "Sign-in address unavailable."}, status_code=403)
                if not user:
                    if request.method == "GET" and "text/html" in request.headers.get("accept", "") and not request.url.path.startswith("/api/"):
                        return RedirectResponse("/login?" + urlencode({"next": request.url.path}), status_code=303)
                    return JSONResponse({"detail": "Sign in to continue."}, status_code=401)
                request.state.user = user
        return await call_next(request)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        if request.url.path.startswith("/auth/"):
            return JSONResponse({"detail": "Invalid sign-in request."}, status_code=422)
        if request.url.path.startswith(('/api/profile', '/api/hermes-projects')):
            return JSONResponse({'detail': 'Invalid profile or project request.'}, status_code=422)
        return await request_validation_exception_handler(request, exc)

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        if settings.auth_enabled:
            response.headers["Cache-Control"] = "no-store"
        for key, value in SECURITY_HEADERS.items():
            response.headers.setdefault(key, value)
        return response

    app.include_router(tool_installs.router)
    app.include_router(roles.router)
    app.include_router(authentication.router)
    app.include_router(agent_tools.admin)
    app.include_router(agent_tools.router)
    app.include_router(health.router)
    app.include_router(release.router)
    app.include_router(updates.router)
    app.include_router(pipeline_packs_routes.router)
    app.include_router(metrics.router)
    app.include_router(services.router)
    app.include_router(system.router)
    app.include_router(tasks.router)
    app.include_router(billing_routes.router)
    app.include_router(key_routes.router)
    app.include_router(media_routes.router)
    app.include_router(project_type_routes.router)
    app.include_router(chat.router)
    app.include_router(mcp_routes.router)
    app.include_router(operations.router)
    app.include_router(github_action_routes.router)
    app.include_router(bug_report_routes.router)
    app.include_router(issue_task_routes.router)
    app.include_router(project_routes.router)
    app.include_router(limit_routes.router)
    app.include_router(failure_routes.router)
    app.include_router(maintenance_routes.router)
    app.include_router(standards_routes.router)
    app.include_router(host_readiness_routes.router)
    app.include_router(models_routes.router)
    app.include_router(route_policy_routes.router)
    app.include_router(coordinator_routes.router)
    app.include_router(telemetry_routes.router)
    app.include_router(profile_routes.router)
    app.include_router(project_bridge.router)
    # The SPA catch-all is registered last so API routes win.
    mount_spa(app, settings.web_dist)
    return app


app = create_app()
