"""Time estimates learned from finished work on this host, per agent and model.

A plan's estimate is a guess made before anything ran. Once tasks have finished, the time they actually took on a given model is a better
guide, so a waiting task also carries a learned estimate: the median working time of the most recent finished tasks on the same agent and
model. Tasks of the same size class are used when there are enough; otherwise every size on that model is scaled by the size classes'
relative hints. Each finished task moves the figure, so it tracks the model as it is used. Nothing here changes the estimate a plan or a
person wrote: that stays on the task, and the scorecard keeps measuring it against what happened.

Only durations and the envelope columns of finished tasks are read; no prompt, output or log."""
from __future__ import annotations

import math
import statistics
import time

from sqlalchemy import func, select
from sqlalchemy.orm import object_session

from job_envelope import SIZE_HINT_MINUTES
from models import Card, Run

MIN_SAMPLES = 3              # fewer finished tasks than this say too little
RECENT = 20                  # the newest finished tasks decide, so the figure follows the model as it changes
WINDOW_S = 180 * 24 * 3600
SCAN = 3000
TTL_S = 30.0

_cache: dict[int, tuple[float, dict]] = {}


def reset() -> None:
    _cache.clear()


def index(s, now: float | None = None) -> dict:
    """Working minutes of recently finished agent tasks, newest first, keyed by (agent, model, size) and by (agent, model)."""
    now = time.time() if now is None else now
    key = id(s.get_bind())
    hit = _cache.get(key)
    if hit and now - hit[0] < TTL_S:
        return hit[1]
    rows = s.execute(select(Card.agent, Card.model, Card.size, func.sum(Run.duration_s)).join(Run, Run.card_id == Card.id).where(
        Card.assignee_type == "agent", Card.column == "done", Card.agent.is_not(None), Card.updated_at >= int(now) - WINDOW_S,
        Run.duration_s.is_not(None)).group_by(Card.id).order_by(Card.id.desc()).limit(SCAN)).all()
    by_size: dict[tuple, list[float]] = {}
    by_model: dict[tuple, list[float]] = {}
    for agent, model, size, seconds in rows:
        if not seconds or seconds <= 0:
            continue
        minutes = seconds / 60
        by_size.setdefault((agent, model or "", size or ""), []).append(minutes)
        hint = SIZE_HINT_MINUTES.get(size or "")
        if hint:
            by_model.setdefault((agent, model or ""), []).append(minutes / hint)     # as a share of its size class, so sizes compare
    out = {"size": by_size, "model": by_model}
    _cache[key] = (now, out)
    return out


def learned(s, agent: str | None, model: str | None, size: str | None) -> dict | None:
    """The learned estimate for a task on this route, or None when too little has finished on it. `basis` says what it was learned from."""
    if not agent:
        return None
    data = index(s)
    same = data["size"].get((agent, model or "", size or ""), [])[:RECENT]
    if len(same) >= MIN_SAMPLES:
        return {"minutes": max(1, math.ceil(statistics.median(same))), "tasks": len(same), "basis": "size"}
    hint = SIZE_HINT_MINUTES.get(size or "")
    shares = data["model"].get((agent, model or ""), [])[:RECENT]
    if hint and len(shares) >= MIN_SAMPLES:
        return {"minutes": max(1, math.ceil(round(statistics.median(shares) * hint, 6))), "tasks": len(shares), "basis": "model"}
    return None


def for_card(card: Card) -> dict | None:
    """The learned estimate for a task that has not finished. A human task, or one already done, has none."""
    if card.assignee_type != "agent" or card.column == "done":
        return None
    s = object_session(card)
    return learned(s, card.agent, card.model, card.size) if s is not None else None


PLANNER_MAX_ROUTES = 12


def planner_text(s, catalog: list[dict] | None = None) -> str:
    """What finished work took here, for the planner: one line per route it may choose that has enough history, with a figure per size class.
    Empty when nothing has been learned yet, so a new installation's prompt is unchanged."""
    if s is None:
        return ""
    allowed = {(e.get("agent"), m) for e in catalog or [] for m in e.get("models", [])}
    routes = sorted(index(s)["model"].items(), key=lambda kv: (-len(kv[1]), kv[0]))
    lines = []
    for (agent, model), shares in routes:
        if len(lines) >= PLANNER_MAX_ROUTES:
            break
        if len(shares) < MIN_SAMPLES or (allowed and (agent, model) not in allowed):
            continue
        parts = []
        for size in SIZE_HINT_MINUTES:
            got = learned(s, agent, model, size)
            if got:
                parts.append(f"{size} {got['minutes']} min" + ("" if got["basis"] == "size" else " (scaled from other sizes)"))
        if parts:
            lines.append(f"- {agent} · {model or 'agent default'}: " + ", ".join(parts) + f"; {min(len(shares), RECENT)} finished tasks")
    if not lines:
        return ""
    return ("Measured working time on this installation (median minutes of recently finished tasks, by route and size class):\n"
            + "\n".join(lines)
            + "\nFor a story on a listed route, start estimate_minutes from the figure for its size and move away from it only when the story "
              "is clearly larger or smaller than usual for that size. These are agent working minutes, not human effort or calendar time. A "
              "route that is not listed has no history here yet: estimate it as before.")
