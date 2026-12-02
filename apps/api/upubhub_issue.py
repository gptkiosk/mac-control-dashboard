"""The `upubhub-push` connector for a newsletter issue: save the issue in the project's `issue/` folder to upubhub as a draft.

A template that writes one newsletter issue (issue/issue.md, issue/meta.json, issue/img/) names the connector, and the operator presses
Push to upubhub on the project's upubhub story. upubhub (1.61 or newer) saves it as a DRAFT issue of a newsletter the operator already
made there. Nothing is published, scheduled or emailed by this push or by upubhub in answer to it: the operator opens the draft on
upubhub, reviews it and publishes it there. Nothing here runs from an agent; the token rules are those of `upubhub_push`.

What goes up:
  1. the pictures the issue uses       POST /api/v1/publish/assets              (kind image; the Markdown is rewritten to the returned URLs)
  2. the issue, as a draft             PUT  /api/v1/publish/newsletters/<id>/issues/<external id>
The newsletter is found by its title (issue/meta.json "newsletter", or the account's only newsletter). Pushing again updates the same
draft; once the issue is published on upubhub it refuses further pushes, so a sent issue is never changed from here.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from urllib.parse import quote

from upubhub_push import DEFAULT_BASE, MAX_IMAGE_BYTES, SOURCE, Client, PushError

KIND = "newsletter_issue"
IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(\s*<?([^)\s>]+)>?(?:\s+\"([^\"]*)\")?\s*\)")
IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
# Text an agent leaves where only the author can supply the words. A draft may carry them; the panel lists them so they are not published.
PLACEHOLDER_RE = re.compile(r"AUTHOR TO (?:CONFIRM|SUPPLY|FILL)|\[(?:placeholder|author|tbd|todo)\b[^\]]*\]|\bTBD\b|\bTODO\b", re.I)
MAX_BODY = 200_000


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")[:80]


def is_issue(root: Path) -> bool:
    """True when the project folder holds a newsletter issue and no course package."""
    root = Path(root)
    return (root / "issue" / "issue.md").is_file() and not (root / "course" / "course.json").exists()


def _inside(root: Path, rel: str) -> Path | None:
    """A regular file inside the issue folder, or None. A link, or a path that leaves the folder, is refused."""
    folder = (root / "issue").resolve()
    path = root / "issue" / rel
    try:
        if path.is_symlink() or not path.is_file() or folder not in path.resolve().parents:
            return None
    except OSError:
        return None
    return path


def read(root: Path) -> dict:
    """The issue as it will be sent: title, subtitle, preview line, body and pictures, with the problems that stop a push and the notes
    that do not. Reads only issue/issue.md, issue/meta.json and the pictures the text names."""
    root = Path(root)
    problems, notes = [], []
    try:
        markdown = (root / "issue" / "issue.md").read_text("utf-8")
    except (OSError, UnicodeError):
        raise PushError("issue/issue.md is missing or not readable text.", 422) from None
    try:
        meta = json.loads((root / "issue" / "meta.json").read_text("utf-8"))
    except (OSError, ValueError, UnicodeError):
        meta = {}
        notes.append("issue/meta.json is missing or not valid JSON, so the title comes from the first heading and there is no subtitle or preview line.")
    meta = meta if isinstance(meta, dict) else {}
    lines = markdown.replace("\r\n", "\n").split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    heading = lines[0][2:].strip() if lines and lines[0].startswith("# ") else ""
    title = " ".join(str(meta.get("title") or heading).split())[:255]
    if heading:                                                    # the title is its own field on upubhub, not a line of the text
        lines.pop(0)
    subtitle = " ".join(str(meta.get("subtitle") or "").split())[:300]
    preview = " ".join(str(meta.get("preview_line") or meta.get("preview_text") or "").split())[:200]
    while lines and not lines[0].strip():
        lines.pop(0)
    if subtitle and lines and lines[0].strip().strip("*_").strip() == subtitle:      # likewise the subtitle, when the text repeats it
        lines.pop(0)
    captions = {str(p.get("file") or p.get("path") or ""): " ".join(str(p.get("caption") or "").split())
                for p in meta.get("pictures", []) if isinstance(p, dict)} if isinstance(meta.get("pictures"), list) else {}
    out, pictures, i = [], [], 0
    while i < len(lines):
        line = lines[i]
        m = IMAGE_RE.fullmatch(line.strip())
        if not m:
            out.append(line); i += 1
            continue
        alt, target, caption = m.group(1).strip(), m.group(2), (m.group(3) or "").strip()
        rel = target.split("#")[0].split("?")[0]
        if re.match(r"^[a-z][a-z0-9+.-]*:", rel, re.I):
            problems.append(f"The picture {rel[:80]} is a web address. Put the file in issue/img and name it from there.")
            out.append(line); i += 1
            continue
        rel = rel.lstrip("./")
        path = _inside(root, rel)
        if path is None or path.suffix.lower() not in IMAGE_TYPES:
            problems.append(f"The picture {rel} is not a PNG, JPEG, WebP or GIF file inside issue/.")
        elif path.stat().st_size > MAX_IMAGE_BYTES:
            problems.append(f"The picture {rel} is larger than {MAX_IMAGE_BYTES // (1024 * 1024)} MB.")
        if not alt:
            problems.append(f"The picture {rel} has no description. upubhub will not publish an issue until every picture has one.")
        # A caption written as its own italic line under the picture becomes the picture's caption.
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        under = lines[j].strip() if j < len(lines) else ""
        wanted = caption or captions.get(rel, "")
        if re.fullmatch(r"[*_][^*_].*[*_]", under) and (not wanted or under.strip("*_").strip() == wanted):
            wanted = wanted or under.strip("*_").strip()
            del lines[i + 1:j + 1]
        pictures.append({"file": rel, "alt": alt, "caption": wanted})
        out.append(f"\x00{len(pictures) - 1}\x00"); i += 1
    body = "\n".join(out).strip() + "\n"
    if not title:
        problems.append("The issue has no title: add \"title\" to issue/meta.json or start issue/issue.md with a # heading.")
    if not body.strip():
        problems.append("issue/issue.md has no text under its title.")
    if len(body) > MAX_BODY:
        problems.append("The issue is longer than upubhub accepts in one issue (200,000 characters).")
    found = sorted({m.group(0) for m in PLACEHOLDER_RE.finditer(body)})
    if found:
        notes.append("The text still has author placeholders (" + ", ".join(found[:6]) + "). The draft will carry them; replace them before you publish.")
    if not preview:
        notes.append("No preview line: add \"preview_line\" to issue/meta.json, or write it on upubhub.")
    newsletter = " ".join(str(meta.get("newsletter") or "").split())[:255]
    number = re.search(r"\bissue\s*#?\s*(\d+)\b", title, re.I)
    return {"title": title, "subtitle": subtitle, "preview_text": preview, "body": body, "pictures": pictures, "newsletter": newsletter,
            "issue_id": f"issue-{number.group(1)}" if number else (_slug(title) or "issue"), "words": len(re.findall(r"\b[\w'’-]+\b", re.sub(r"\x00\d+\x00", "", body))),
            "problems": problems, "notes": notes}


def plan(root: Path) -> dict:
    """What a push would send, without sending anything."""
    issue = read(root)
    return {"kind": KIND, "external_source": SOURCE, "title": issue["title"], "subtitle": issue["subtitle"], "preview_text": issue["preview_text"],
            "newsletter": issue["newsletter"] or None, "words": issue["words"], "images": len(issue["pictures"]), "issue_id": issue["issue_id"],
            "problems": issue["problems"], "notes": issue["notes"]}


def choose_newsletter(found: list, wanted: str) -> dict:
    """The newsletter to save into: the one whose title matches, or the only one. Otherwise a refusal that lists the choices."""
    rows = [n for n in found if isinstance(n, dict) and isinstance(n.get("work_id"), int)]
    if not rows:
        raise PushError("This upubhub account has no newsletter yet. Create it on upubhub first (New work, Newsletter); the push only adds a draft issue to it.", 409)
    if wanted:
        match = [n for n in rows if str(n.get("title", "")).strip().lower() == wanted.lower()]
        if len(match) == 1:
            return match[0]
        raise PushError(f"No newsletter titled \"{wanted}\" on this upubhub account" + (" (more than one has that title)" if match else "")
                        + ". It has: " + ", ".join(f"\"{n.get('title')}\"" for n in rows[:8]) + ". Set \"newsletter\" in issue/meta.json to one of them.", 409)
    if len(rows) == 1:
        return rows[0]
    raise PushError("This upubhub account has more than one newsletter: " + ", ".join(f"\"{n.get('title')}\"" for n in rows[:8])
                    + ". Set \"newsletter\" in issue/meta.json to the one this issue belongs to.", 409)


def _picture_line(url: str, alt: str, caption: str) -> str:
    alt = re.sub(r"\s+", " ", re.sub(r"[\[\]\r\n]+", " ", alt)).strip()
    caption = re.sub(r"\s+", " ", caption.replace('"', "'")).strip()
    return f"![{alt}]({url}" + (f' "{caption}"' if caption else "") + ")"


def push(root: Path, token: str, *, base: str = DEFAULT_BASE, previous: dict | None = None, opener=None, progress=None) -> dict:
    """Check the issue, then save it as a draft. Returns the receipt (ids and links, never the token); raises PushError before sending
    anything when the issue does not pass."""
    root = Path(root)
    issue = read(root)
    if issue["problems"]:
        raise PushError(f"The issue has {len(issue['problems'])} problem(s); fix them first:\n- " + "\n- ".join(issue["problems"][:15]), 422)
    say = progress or (lambda _m: None)
    client = Client(base, token, opener)
    found = client.send("GET", "/api/v1/publish/newsletters")
    newsletter = choose_newsletter(found if isinstance(found, list) else [], issue["newsletter"])
    receipt = {"kind": KIND, "external_source": SOURCE, "pushed_at": None, "upubhub": base, "images": dict((previous or {}).get("images") or {}),
               "newsletter": {"work_id": newsletter["work_id"], "title": newsletter.get("title")}, "issue": None, "notes": issue["notes"]}
    body = issue["body"]
    for n, picture in enumerate(issue["pictures"]):
        path = root / "issue" / picture["file"]
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        url = receipt["images"].get(digest)
        if not url:
            say(f"Uploading picture {picture['file']}")
            url = client.upload_image(path)
            receipt["images"][digest] = url
        body = body.replace(f"\x00{n}\x00", _picture_line(url, picture["alt"], picture["caption"]))
    external_id = f"{_slug(newsletter.get('slug') or newsletter.get('title') or 'newsletter') or 'newsletter'}:{issue['issue_id']}"
    say("Saving the draft issue")
    payload = {"external_source": SOURCE, "title": issue["title"], "body_markdown": body}
    if issue["subtitle"]:
        payload["subtitle"] = issue["subtitle"]
    if issue["preview_text"]:
        payload["preview_text"] = issue["preview_text"]
    saved = client.send("PUT", f"/api/v1/publish/newsletters/{newsletter['work_id']}/issues/{quote(external_id, safe=':')}", payload)
    receipt["issue"] = {"external_id": external_id, "chapter_id": saved.get("chapter_id"), "created": saved.get("created"), "changed": saved.get("changed"),
                        "status": saved.get("status"), "title": issue["title"],
                        "url_path": saved.get("edit_path") or f"/dashboard/works/{newsletter['work_id']}"}
    receipt["pushed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    return receipt
