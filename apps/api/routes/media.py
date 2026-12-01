"""Operator-run media: MCD calls fal with the saved key, or the operator adds a file made elsewhere; the project folder is only data."""
import json
import re
import shutil
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

import media_generate as mg
import media_state
import media_plan
import profiles
import project_types
import projects
from deps import get_session
from settings import get_settings

router = APIRouter(prefix="/api/media")


def fail(exc):
    raise HTTPException(exc.status, str(exc)) from None


def project_of(s, root):
    """The project whose working folder this is (the newest one), or None."""
    from models import Project
    best = None
    for p in s.scalars(select(Project)):
        try:
            if Path(projects.document(p)["working_dir"]).expanduser().resolve() == root and (best is None or p.id > best.id):
                best = p
        except (OSError, RuntimeError, KeyError):
            continue
    return best


def project_note(s, root, text, identity):
    """Mirror a media decision into the ledger of the project whose working folder this is (the newest one), so the project remembers it."""
    best = project_of(s, root)
    if best is not None:
        projects.memory(s, best, "decision", text, identity)
        s.commit()


def operator(request):
    return profiles.owner(request)            # agents and project bridges get 403


@router.get("/folders")
def folders(request: Request):
    operator(request)
    settings = get_settings()
    found = []
    for root in settings.workdir_roots:
        root = Path(root).expanduser()
        if not root.is_dir():
            continue
        for path in [root, *sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("."))]:
            real = mg.approval.resolve_workdir(str(path), settings.workdir_roots)
            if real is not None and mg.inside(real, "media/slots.json") is not None:
                found.append({"path": str(real), "name": real.name})
    return {"folders": found}


class FolderQuery(BaseModel):
    model_config = ConfigDict(extra="forbid")
    working_dir: str = Field(max_length=500)


def published_files(root, slot):
    """The files a published slot made inside the project (an image, or a clip with its WebM and poster). Never a path outside the folder."""
    name = slot["name"]
    rels = [f"assets/video/{name}.mp4", f"assets/video/{name}.webm", f"assets/video/{name}.jpg"] if slot["kind"] == "video" else [f"assets/img/{name}.jpg"]
    return [p for p in (mg.inside(root, r) for r in rels) if p is not None]


def unused_takes(root, slots_):
    """Generated takes that are no longer needed: the candidate files (and their notes) of slots you have already decided, published or skipped.
    A slot with takes still waiting for your decision is never listed, including a published slot you asked to regenerate."""
    folder = root / "media" / "candidates"
    if not folder.is_dir():
        return []
    decided = {name for name, slot in slots_.items() if (mg.is_published(root, slot) or media_state.entry(root, name)["skipped"]) and not media_state.unreviewed(root, name)}
    found = []
    for path in sorted(folder.iterdir()):
        try:
            if path.is_symlink() or not path.is_file() or path.resolve().parent != folder.resolve():
                continue
        except OSError:
            continue
        if path.suffix == ".json":                       # a take's note sits beside it with the same name
            owned = any(mg.candidate_of(slot, path.stem + ext) for slot in decided for ext in mg.CANDIDATE_SUFFIXES)
        else:
            owned = any(mg.candidate_of(slot, path.name) for slot in decided)
        if owned:
            found.append(path)
    return found


def folder_storage(root, slots_):
    published = sum(p.stat().st_size for slot in slots_.values() if mg.is_published(root, slot) for p in published_files(root, slot))
    unused = unused_takes(root, slots_)
    return {"published_bytes": published, "unused_bytes": sum(p.stat().st_size for p in unused), "unused_count": len([p for p in unused if p.suffix != ".json"])}


def folder_cost(s, settings, root, slots_, tiers):
    """What a folder's media has cost so far (the ledger's estimates for finished runs) and what the slots still to make would cost at the project's default tiers.
    Estimates only: fal's invoice is the truth. A slot with candidates waiting for review needs no new spend, so it is not counted as left to make."""
    left, unknown, remaining = 0, 0, 0.0
    cand_dir = root / "media" / "candidates"
    for name, slot in slots_.items():
        if mg.is_published(root, slot) or media_state.entry(root, name)["skipped"]:
            continue
        if cand_dir.is_dir() and any(mg.candidate_of(name, f.name) for f in cand_dir.iterdir()):
            continue
        left += 1
        estimate = mg.quick_plan(s, slot, tiers.get(slot["kind"], "standard"))["estimate_usd"]
        if estimate is None:
            unknown += 1
        else:
            remaining += estimate
    done = [r for r in mg.runtime(settings).ledger.rows() if r.get("status") == "done" and r.get("folder") == str(root)]
    return {"remaining_usd": round(remaining, 2), "remaining_items": left, "unpriced": unknown,
            "spent_usd": round(sum(r.get("estimate_usd") or 0 for r in done), 2), "spent_runs": len(done)}


@router.get("/slots")
def slots(working_dir: str, request: Request, s: Session = Depends(get_session)):
    operator(request)
    settings = get_settings()
    try:
        root = mg.project_root(settings, working_dir)
        items = mg.load_slots(root)
    except mg.MediaError as exc:
        fail(exc)
    out = []
    plan_hash = media_plan.digest(root)
    for slot in items.values():
        folder = "video" if slot["kind"] == "video" else "img"
        published = mg.is_published(root, slot)
        candidates = sorted(p.name for p in (root / "media" / "candidates").iterdir() if mg.candidate_of(slot["name"], p.name)) if (root / "media" / "candidates").is_dir() else []
        needs = [n for n in (slot.get("from_still"), slot.get("first_still"), slot.get("last_still")) if n]
        waiting = [n for n in needs if mg.inside(root, f"assets/img/{n}.jpg") is None]
        decision = media_state.entry(root, slot["name"])
        out.append({"name": slot["name"], "kind": slot["kind"], "skipped": decision["skipped"], "history": decision["history"], "world": slot.get("world"), "purpose": slot.get("purpose", ""), "prompt": slot["prompt"],
                    "plan_sha256": plan_hash, "width": slot.get("width",1920), "height": slot.get("height",1080), "resolution": slot.get("resolution"), "seconds": slot.get("seconds"), "published": published, "unreviewed": media_state.unreviewed(root, slot["name"]), "published_bytes": sum(p.stat().st_size for p in published_files(root, slot)) if published else 0, "candidates": candidates, "made_with": made_with(root, slot["name"]) if published else None, "candidate_made_with": {c: take_made_with(root, c) for c in candidates}, "inbox": (lambda f: f.name if f else None)(mg.inbox_file(root, slot)), "waiting_for_stills": waiting,
                    "plans": {tier: mg.quick_plan(s, slot, tier) for tier in mg.TIERS}})
    summary = media_state.summary(out, lambda x: x["published"])
    owner = project_of(s, root)
    tiers = project_types.media_default_tiers(projects.document(owner).get("project_type") if owner else None, settings)
    return {"working_dir": str(root), "slots": out, "summary": summary, "default_tiers": tiers, "cost": folder_cost(s, settings, root, items, tiers),
            "storage": folder_storage(root, items), "own_source": own_source(owner, settings), "own_max_bytes": mg.OWN_MAX}


def _made(meta):
    """{'tool', 'model'} from a take's or a published file's record, or None when it has none."""
    if not isinstance(meta, dict) or not str(meta.get("tool") or "").strip():
        return None
    return {"tool": str(meta["tool"])[:120], "model": str(meta.get("model") or "")[:160]}


def made_with(root, name):
    """Which tool and model made a slot's published file, from media/provenance.json."""
    path = mg.inside(root, "media/provenance.json")
    try:
        return _made(json.loads(path.read_text()).get(name)) if path else None
    except (OSError, ValueError, AttributeError):
        return None


def take_made_with(root, candidate):
    """Which tool and model made one take, from the record written beside it."""
    path = mg.inside(root, "media/candidates/" + Path(candidate).with_suffix(".json").name)
    try:
        return _made(json.loads(path.read_text())) if path else None
    except (OSError, ValueError):
        return None


def own_source(project, settings):
    """The tool this project's template says its pictures are made in, when that is not fal in Media studio (for example "Codex images").
    None when the project has no such setting. Only a label for the panel: it grants and blocks nothing."""
    if project is None:
        return None
    import project_intake
    value = str(project_intake.values(projects.document(project), settings).get("art_source") or "").strip()
    if not value or re.search(r"\bfal\b|existing", value, re.I):
        return None
    return value[:60]


@router.post("/candidate", status_code=201)
async def add_candidate(working_dir: str, slot: str, tool: str, request: Request, s: Session = Depends(get_session)):
    """Add a picture the operator made in another tool as a candidate of a slot: the raw request body is the file. No provider call, no spend."""
    identity = operator(request)
    try:
        root = mg.project_root(get_settings(), working_dir)
        item = mg.load_slots(root).get(slot)
    except mg.MediaError as exc:
        fail(exc)
    if item is None:
        raise HTTPException(404, "Unknown media slot.")
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > mg.OWN_MAX:
        raise HTTPException(413, f"A picture can be at most {mg.OWN_MAX // (1024 * 1024)} MB.")
    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > mg.OWN_MAX:
            raise HTTPException(413, f"A picture can be at most {mg.OWN_MAX // (1024 * 1024)} MB.")
    try:
        name = mg.add_own(root, item, bytes(data), tool)
    except mg.MediaError as exc:
        fail(exc)
    media_state.record(root, slot, "added", f"{name} made with {' '.join(tool.split())}", identity)
    project_note(s, root, f"Added {name}, made with {' '.join(tool.split())}, as a take for media slot {slot}. Nothing was generated or spent.", identity)
    return {"candidate": name, "slot": slot}


class GenerateIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    working_dir: str = Field(max_length=500)
    slot: str = Field(max_length=60)
    tier: str = Field(default="standard", pattern="^(draft|standard|premium)$")
    model: str | None = Field(default=None, max_length=160)
    count: int = Field(default=1, ge=1, le=4)
    aspect: str | None = Field(default=None, pattern=r"^\d{1,2}:\d{1,2}$")      # None: use the slot's own shape
    expected_sha256: str | None = Field(default=None, pattern=r'^[a-f0-9]{64}$')
    confirm_spend: bool = False
    regenerate: bool = False      # a slot that is already published is only regenerated when this is said outright
    another_take: bool = False    # a slot with candidates still waiting for review is only generated again when this is said outright


@router.post("/generate", status_code=202)
def generate(body: GenerateIn, request: Request, s: Session = Depends(get_session)):
    identity = operator(request)
    settings = get_settings()
    if not body.confirm_spend:
        raise HTTPException(422, "Confirm that this spends from your fal account.")
    key = profiles.credential(s, identity, "fal", settings)
    if not key:
        raise HTTPException(422, "Save your fal key first (Profile, Private credentials).")
    try:
        root = mg.project_root(settings, body.working_dir)
    except mg.MediaError as exc: fail(exc)
    with mg.plan_lock(root):
        return _generate_locked(body, settings, identity, key, root, s)


def _generate_locked(body, settings, identity, key, root, s):
    if body.expected_sha256 and body.expected_sha256 != media_plan.digest(root):
        raise HTTPException(409,'The media plan changed. Refresh estimates and confirm spending for the current plan.')
    try:
        items = mg.load_slots(root)
        slot = items.get(body.slot)
        if slot is None:
            raise mg.MediaError("Unknown slot.")
        endpoint, payload = mg.build_request(root, slot, body.tier, body.model, body.aspect)
    except mg.MediaError as exc:
        fail(exc)
    jobs = mg.runtime(settings)
    if mg.is_published(root, slot) and not body.regenerate:
        raise HTTPException(409, f"{body.slot} is already published. Choose Regenerate if you really want a new one.")
    waiting = media_state.unreviewed(root, body.slot)
    if waiting and not body.another_take:
        raise HTTPException(409, f"{body.slot} already has {waiting} generation{'s' if waiting != 1 else ''} waiting for your review, and they have already been paid for. "
                                 "Review, accept or reject them first, or choose Another take if you want to pay for more.")
    if jobs.active_for(root, body.slot):
        raise HTTPException(409, f"A generation for {body.slot} is already running. Wait for it to finish.")
    estimate = mg.estimate_for(s, endpoint, payload)
    ids = [jobs.submit(settings, key, root, slot, endpoint, payload, estimate, {"owner": identity, "tier": body.tier, "regenerate": body.regenerate}) for _ in range(body.count)]
    return {"jobs": ids, "endpoint": endpoint, "estimate_usd_each": estimate}


@router.get("/jobs/{job_id}")
def job(job_id: str, request: Request):
    operator(request)
    found = mg.runtime(get_settings()).get(job_id)
    if found is None:
        raise HTTPException(404, "Unknown job. MCD may have restarted; the ledger lists finished and failed runs.")
    return found


@router.get("/ledger")
def ledger(request: Request):
    operator(request)
    rows = mg.runtime(get_settings()).ledger.rows()
    done = [r for r in rows if r.get("status") == "done"]
    seen, repeats, repeat_usd = set(), 0, 0.0
    for r in done:
        key = (r.get("folder"), r.get("slot"), r.get("endpoint"))
        if key in seen:
            repeats += 1
            repeat_usd += r.get("estimate_usd") or 0
        seen.add(key)
    unpriced = sum(1 for r in done if r.get("estimate_usd") is None)
    return {"rows": rows[-50:], "runs": len(rows), "done": len(done), "estimated_usd": round(sum(r.get("estimate_usd") or 0 for r in done), 4),
            "unpriced": unpriced, "repeats": repeats, "repeat_usd": round(repeat_usd, 4),
            "note": "Estimates are an upper bound from listed or your own prices and are not invoices; fal's usage page is authoritative."}


@router.get("/candidate")
def candidate(working_dir: str, name: str, request: Request):
    """One candidate file, so the panel can show it for a visual decision. Operator-only; only `<slot>-<number>.<media>` files inside media/candidates."""
    operator(request)
    try:
        root = mg.project_root(get_settings(), working_dir)
    except mg.MediaError as exc:
        fail(exc)
    slot = re.sub(r"-\d+\.[a-z0-9]+$", "", name)
    if Path(name).name != name or not mg.SLOT_RE.fullmatch(slot) or not mg.candidate_of(slot, name):
        raise HTTPException(404, "No such candidate.")
    path = mg.candidate_file(root, name)
    if path is None:
        raise HTTPException(404, "No such candidate.")
    return FileResponse(path, media_type=mg.CANDIDATE_TYPES[path.suffix], headers={"Cache-Control": "private, max-age=300", "Content-Disposition": "inline"})


@router.get("/published")
def published(working_dir: str, name: str, request: Request):
    """The published file of a slot, so the studio can show what was made. Operator-only; only a slot named in media/slots.json that is published."""
    operator(request)
    try:
        root = mg.project_root(get_settings(), working_dir)
        slot = mg.load_slots(root).get(name) if mg.SLOT_RE.fullmatch(name) else None
    except mg.MediaError as exc:
        fail(exc)
    files = published_files(root, slot) if slot else []
    path = next((p for p in files if p.suffix in (".mp4", ".jpg")), None)
    if path is None:
        raise HTTPException(404, "That slot is not published.")
    return FileResponse(path, media_type="video/mp4" if path.suffix == ".mp4" else "image/jpeg", headers={"Cache-Control": "private, max-age=60", "Content-Disposition": "inline"})


class ClearIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    working_dir: str = Field(max_length=500)
    confirm: bool = False


@router.post("/clear-unused")
def clear_unused(body: ClearIn, request: Request, s: Session = Depends(get_session)):
    """Delete the generated takes of slots you have already decided. Published files, the project's other files and takes waiting for review are never touched."""
    identity = operator(request)
    if not body.confirm:
        raise HTTPException(422, "Confirm the deletion first. It cannot be undone, and the takes cost money to make.")
    try:
        root = mg.project_root(get_settings(), body.working_dir)
        slots_ = mg.load_slots(root)
    except mg.MediaError as exc:
        fail(exc)
    doomed = unused_takes(root, slots_)
    freed = 0
    for path in doomed:
        try:
            size = path.stat().st_size
            path.unlink()
            freed += size
        except OSError:
            continue
    count = len([p for p in doomed if p.suffix != ".json"])
    project_note(s, root, f"Cleared {count} unused media take{'' if count == 1 else 's'} ({freed // 1024} KB). Published media and takes waiting for review were kept.", identity)
    return {"deleted": count, "freed_bytes": freed}


class PublishIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    working_dir: str = Field(max_length=500)
    slot: str = Field(max_length=60)


@router.post("/publish")
def publish(body: PublishIn, request: Request, s: Session = Depends(get_session)):
    """Publish the picked file for a slot: validate, convert, and record provenance, with MCD's own code (nothing from the folder is run)."""
    identity = operator(request)
    settings = get_settings()
    try:
        root = mg.project_root(settings, body.working_dir)
        slot = mg.load_slots(root).get(body.slot)
        if slot is None:
            raise mg.MediaError("Unknown slot.")
        tracked = [str(p.relative_to(root)) for p in published_files(root, slot)] + [str(p.relative_to(root)) for p, _ in mg.derived_copies(root, slot)]
        before, old_source = mg.file_facts(root, tracked), _source_sha(root, slot)
        files = mg.publish(root, slot)
    except mg.MediaError as exc:
        fail(exc)
    refreshed, stale = mg.refresh_derived(root, slot, root / files[0]["path"]) if slot["kind"] == "image" else ([], [])
    records = mg.update_hash_records(root, before, mg.file_facts(root, tracked), (old_source, _source_sha(root, slot))) if before else []
    names = ", ".join(f["path"] for f in files)
    media_state.record(root, body.slot, "published", names, identity)
    project_note(s, root, f"Published media slot {body.slot}: {names}." + (f" Re-made the site's copies: {', '.join(refreshed)}." if refreshed else "")
                 + (f" Updated the hashes in {', '.join(records)}." if records else "")
                 + (f" These copies still show the previous picture and need a story to rebuild them: {', '.join(stale)}." if stale else ""), identity)
    return {"published": body.slot, "files": files, "refreshed": refreshed, "stale": stale, "records": records}


def _source_sha(root, slot):
    try:
        entry = json.loads((root / "media" / "provenance.json").read_text()).get(slot["name"])
    except (OSError, ValueError, AttributeError):
        return None
    return entry.get("source_sha256") if isinstance(entry, dict) else None


class DecisionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    working_dir: str = Field(max_length=500)
    slot: str = Field(max_length=60)
    event: str = Field(pattern="^(skip|unskip|reject)$")
    note: str = Field(default="", max_length=300)


@router.post("/decision")
def decision(body: DecisionIn, request: Request, s: Session = Depends(get_session)):
    """Record a decision about a slot that is not a generation: skip it (the site ships on its fallback), restore it, or reject the candidates it has."""
    identity = operator(request)
    try:
        root = mg.project_root(get_settings(), body.working_dir)
        slot = mg.load_slots(root).get(body.slot)
        if slot is None:
            raise mg.MediaError("Unknown slot.")
    except mg.MediaError as exc:
        fail(exc)
    event = {"skip": "skipped", "unskip": "restored", "reject": "rejected"}[body.event]
    if event == "skipped" and mg.is_published(root, slot):
        raise HTTPException(409, f"{body.slot} is already published; there is nothing to skip.")
    entry = media_state.record(root, body.slot, event, body.note, identity)
    words = {"skipped": "Skipped media slot", "restored": "Restored media slot", "rejected": "Rejected the candidates for media slot"}[event]
    project_note(s, root, f"{words} {body.slot}" + (f": {body.note}" if body.note else ".") + (" The site ships on its fallback." if event == "skipped" else ""), identity)
    return {"slot": body.slot, "skipped": entry["skipped"]}


@router.get("/project/{project_id}")
def project_media(project_id: int, request: Request, s: Session = Depends(get_session)):
    """Whether a project's working folder has media slots, and where its media decisions stand. Never fails for a project without media."""
    operator(request)
    from models import Project
    p = s.get(Project, project_id)
    if p is None:
        raise HTTPException(404, "Unknown project.")
    try:
        root = mg.project_root(get_settings(), projects.document(p)["working_dir"])
    except (mg.MediaError, KeyError):
        return {"available": False}
    try:
        slots_ = mg.load_slots(root)
    except mg.MediaError as exc:
        # A file that exists but is rejected is not "no slots": say why, so the operator is not left guessing.
        return {"available": False} if mg.inside(root, "media/slots.json") is None else {"available": False, "error": str(exc)}
    rows = [{"name": n, "skipped": media_state.entry(root, n)["skipped"]} for n in slots_]
    summary = media_state.summary(rows, lambda x: mg.is_published(root, slots_[x["name"]]))
    settings = get_settings()
    tiers = project_types.media_default_tiers(projects.document(p).get("project_type"), settings)
    return {"available": True, "working_dir": str(root), "summary": summary, "cost": folder_cost(s, settings, root, slots_, tiers)}


class PickIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    working_dir: str = Field(max_length=500)
    slot: str = Field(max_length=60)
    candidate: str = Field(max_length=120)


@router.post("/pick")
def pick(body: PickIn, request: Request, s: Session = Depends(get_session)):
    """Copy a candidate into media/inbox so the project's own ingest step can publish it. Copies files only; no project code runs."""
    operator(request)
    settings = get_settings()
    try:
        root = mg.project_root(settings, body.working_dir)
        slot = mg.load_slots(root).get(body.slot)
    except mg.MediaError as exc:
        fail(exc)
    if slot is None or Path(body.candidate).name != body.candidate or not mg.candidate_of(body.slot, body.candidate):
        raise HTTPException(422, "Choose one of this slot's candidates.")
    source = mg.candidate_file(root, body.candidate)
    if source is None:
        raise HTTPException(404, "That candidate no longer exists.")
    inbox = root / "media" / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    for old in inbox.glob(body.slot + ".*"):
        old.unlink()
    shutil.copy(source, inbox / (body.slot + source.suffix))
    side = source.with_suffix(".json")
    if side.is_file():
        shutil.copy(side, inbox / (body.slot + ".json"))
    identity = profiles.owner(request)
    media_state.record(root, body.slot, "accepted", body.candidate, identity)
    project_note(s, root, f"Accepted candidate {body.candidate} for media slot {body.slot}.", identity)
    return {"copied": f"media/inbox/{body.slot}{source.suffix}", "next": f"python3 tools/media/media.py ingest {body.slot}"}


# ------------------------------------------------------------------ reference art (uploaded by the operator, read by agents)
import media_references as refs


def _ref_root(working_dir):
    try:
        return mg.project_root(get_settings(), working_dir)
    except mg.MediaError as exc:
        fail(exc)


@router.get("/references")
def references(working_dir: str, request: Request):
    """The reference images of a project folder, oldest first."""
    operator(request)
    root = _ref_root(working_dir)
    return {"references": refs.listing(root), "max_bytes": refs.REF_MAX, "max_count": refs.REF_COUNT, "usage": refs.usage(root)}


@router.get("/reference")
def reference(working_dir: str, name: str, request: Request):
    """One reference image, for its thumbnail. Operator-only; only image files inside media/references."""
    operator(request)
    path = refs.file_of(_ref_root(working_dir), name)
    if path is None:
        raise HTTPException(404, "No such reference image.")
    return FileResponse(path, media_type=refs.TYPES[path.suffix.lower()], headers={"Cache-Control": "private, max-age=300", "Content-Disposition": "inline"})


@router.post("/references", status_code=201)
async def upload_reference(working_dir: str, name: str, request: Request, s: Session = Depends(get_session)):
    """Upload one image as the raw request body (no multipart parser needed). The bytes must be a PNG, JPEG, WebP or GIF."""
    identity = operator(request)
    root = _ref_root(working_dir)
    declared = request.headers.get("content-length")
    if declared and declared.isdigit() and int(declared) > refs.REF_MAX:
        raise HTTPException(413, f"Images can be at most {refs.REF_MAX // (1024 * 1024)} MB.")
    data = bytearray()
    async for chunk in request.stream():
        data += chunk
        if len(data) > refs.REF_MAX:
            raise HTTPException(413, f"Images can be at most {refs.REF_MAX // (1024 * 1024)} MB.")
    try:
        row = refs.save(root, name, bytes(data))
    except refs.ReferenceError_ as exc:
        raise HTTPException(exc.status, str(exc)) from None
    project_note(s, root, f"Added reference art {row['path']} for agents to follow.", identity)
    return row


class ReferenceOut(BaseModel):
    model_config = ConfigDict(extra="forbid")
    working_dir: str = Field(max_length=500)
    name: str = Field(max_length=80)


@router.post("/references/remove")
def remove_reference(body: ReferenceOut, request: Request, s: Session = Depends(get_session)):
    identity = operator(request)
    root = _ref_root(body.working_dir)
    try:
        refs.remove(root, body.name)
    except refs.ReferenceError_ as exc:
        raise HTTPException(exc.status, str(exc)) from None
    project_note(s, root, f"Removed reference art media/references/{body.name}.", identity)
    return {"references": refs.listing(root), "usage": refs.usage(root)}


@router.get("/storage")
def storage(request: Request, s: Session = Depends(get_session)):
    """Media space per project (references, generated takes, the whole media folder), largest first, and the disk the projects live on.
    For Housekeeping and the Media studio; read-only."""
    operator(request)
    from models import Project
    settings = get_settings()
    rows, seen = [], set()
    for p in s.scalars(select(Project).order_by(Project.id.desc())):
        try:
            root = mg.project_root(settings, projects.document(p)["working_dir"])
        except (mg.MediaError, KeyError, OSError, ValueError):
            continue
        if root in seen:
            continue
        seen.add(root)
        use = refs.usage(root)
        if use["media_bytes"]:
            rows.append({"project_id": p.id, "title": projects.document(p).get("title", ""), "state": p.state, **{k: use[k] for k in ("references_bytes", "candidates_bytes", "media_bytes")}})
    rows.sort(key=lambda r: r["media_bytes"], reverse=True)
    disk = None
    for root in settings.workdir_roots:
        try:
            u = shutil.disk_usage(Path(root).expanduser())
            disk = {"free_bytes": u.free, "total_bytes": u.total}
            break
        except OSError:
            continue
    return {"projects": rows[:50], "total_media_bytes": sum(r["media_bytes"] for r in rows),
            "total_candidates_bytes": sum(r["candidates_bytes"] for r in rows), "disk": disk}



class EditSlotIn(BaseModel):
    model_config = ConfigDict(extra='forbid')
    working_dir: str = Field(max_length=500)
    slot: str = Field(max_length=60, pattern=r'^[a-z0-9][a-z0-9-]{0,59}$')
    expected_sha256: str = Field(pattern=r'^[a-f0-9]{64}$')
    prompt: str | None = Field(default=None, min_length=1, max_length=4000)
    purpose: str | None = Field(default=None, max_length=500)
    world: str | None = Field(default=None, max_length=80)
    width: int | None = Field(default=None, ge=128, le=4096, strict=True)
    height: int | None = Field(default=None, ge=128, le=4096, strict=True)
    resolution: str | None = Field(default=None, max_length=8)
    seconds: list[int] | None = Field(default=None, min_length=2, max_length=2)
    revise_published: bool = False     # a published slot's plan is only changed when this is said outright; its file stays until a new take is accepted


@router.patch('/slots')
def edit_slot(body: EditSlotIn, request: Request, s: Session = Depends(get_session)):
    import media_plan
    identity = operator(request)
    settings = get_settings()
    changes = body.model_dump(exclude_unset=True, exclude={'working_dir', 'slot', 'expected_sha256', 'revise_published'})
    if any(v is None for k,v in changes.items() if k != 'resolution'): raise HTTPException(422, 'Use a value rather than null for an edited field.')
    if 'seconds' in changes and any(type(v) is not int or not 2 <= v <= 10 for v in changes['seconds']):
        raise HTTPException(422, 'Video duration must be between 2 and 10 seconds.')
    try:
        root = mg.project_root(settings, body.working_dir)
        with mg.plan_lock(root):
            result = media_plan.update(root, body.slot, body.expected_sha256, changes, mg.runtime(settings), body.revise_published)
    except mg.MediaError as exc: fail(exc)
    except OSError: raise HTTPException(422,'The media inventory cannot be updated. Check workspace write access and refresh before retrying.') from None
    project_note(s, root, 'Operator '+('revised published' if body.revise_published else 'edited ungenerated')+' media plan '+body.slot+' ('+', '.join(result['changed'])+'); fresh estimates and separate generation/spend confirmation required.', identity)
    return result
