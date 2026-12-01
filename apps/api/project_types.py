"""Project types: what each kind of project we deliver needs, where it fails, and where a person must look and sign off.

A type is a small data file (packs/project-types/<id>.json, or the operator's own copy in <data>/project-types/ which wins) holding planner text, known
failure points, the human sign-offs and visual checks, and a few named checks that run over a proposed plan. Checks only inspect the plan's stories;
they warn or block submission according to severity, and never run model output. Failure points are meant to grow: when a project fails for a reason that could have been
planned around, add it to the type so the next plan avoids it.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from pipeline_packs import NAME_RE, REQUIRE_KINDS

CHECK_KINDS = {"has_story", "order", "not_agent_for", "requires_story"}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")
MAX_BYTES = 40_000
LEGACY_TYPES = {'web-app', 'website-property'}


def _dirs(settings):
    from settings import REPO_ROOT
    mine = Path(settings.data_dir) / "project-types" if settings is not None else None
    import pipeline_packs
    installed = pipeline_packs.type_dirs(settings) if settings is not None else []
    return [d for d in (mine, *installed, Path(REPO_ROOT) / "packs" / "project-types") if d is not None]


def _valid(t):
    """A template is usable only if every part has the expected shape and every pattern compiles; a broken one is ignored, never half-used."""
    try:
        if not ID_RE.fullmatch(t["id"]) or not isinstance(t["label"], str) or not isinstance(t["summary"], str) or not isinstance(t["planner_text"], str):
            return False
        for key in ("suggest", "keys", "guides", "failure_points", "human_signoffs"):
            if not isinstance(t.get(key, []), list) or not all(isinstance(x, str) for x in t.get(key, [])):
                return False
        tiers = t.get("media_default_tiers", {})
        from project_intake import valid_fields, valid_questions
        if not valid_questions(t.get('intake_questions', [])):
            return False
        if 'customize' in t and (not valid_fields(t['customize']) or 'intake_questions' in t):
            return False
        if not _valid_requires(t.get('requires', {})):
            return False
        # A placeholder names a setting with a closed value set; free text never enters the plan text.
        closed = {f['id'] for f in t.get('customize', []) if f['type'] != 'text'}
        for text in (t['planner_text'], t.get('visual_checks', ''), *t.get('failure_points', []), *t.get('human_signoffs', [])):
            if not isinstance(text, str) or text.count('{{') != len(re.findall(r'\{\{([a-z0-9_]+)\}\}', text)) or \
                    set(re.findall(r'\{\{([a-z0-9_]+)\}\}', text)) - closed:
                return False
        if not isinstance(tiers, dict) or not all(k in {"image", "video"} and v in {"draft", "standard", "premium"} for k, v in tiers.items()):
            return False
        for pattern in t.get("suggest", []):
            re.compile(pattern)
        seen = set()
        for c in t.get("checks", []):
            if c["kind"] not in CHECK_KINDS or c["id"] in seen or c.get("severity", "warn") not in {"warn", "info", "block"} or not isinstance(c["message"], str):
                return False
            seen.add(c["id"])
            for field in ("match", "first", "then", "requires_match"):
                if field in c:
                    re.compile(c[field])
            if c["kind"] == "order" and not (c.get("first") and c.get("then")):
                return False
            if c["kind"] == "requires_story" and not (c.get("match") and c.get("requires_match")):
                return False
        return True
    except (KeyError, TypeError, re.error):
        return False


PLACEHOLDER = re.compile(r"\{\{([a-z0-9_]+)\}\}")


def _valid_requires(r):
    if not isinstance(r, dict) or set(r) - {'app_min', *REQUIRE_KINDS}:
        return False
    if 'app_min' in r and not (isinstance(r['app_min'], str) and re.fullmatch(r"\d{1,4}\.\d{1,4}\.\d{1,6}", r['app_min'])):
        return False
    return all(isinstance(r.get(k, []), list) and len(r.get(k, [])) <= 12 and all(isinstance(x, str) and NAME_RE.fullmatch(x) for x in r.get(k, []))
               for k in REQUIRE_KINDS)


LINKS = {'app': '/profile#updates', 'agents': '/profile#agent-tools', 'system_tools': '/profile#system-tools', 'checks': '/profile#updates',
         'providers': '/profile#credentials-profile', 'services': ''}


def tool_status(kind, name, settings=None, saved=None):
    """(status, detail) for one approved tool on this host: ready, missing, unknown (this dashboard does not know it) or info.
    Local reads only. Provider keys are checked only when the caller passes the user's saved credential names."""
    import host_readiness
    import pipeline_packs
    if kind == 'agents':
        from agents import REGISTRY
        if name not in REGISTRY:
            return 'unknown', f'{name} is not an agent this dashboard version runs; update the dashboard.'
        have = settings is not None and REGISTRY[name].available(settings)
        return ('ready', f'{name} is installed.') if have else ('missing', f'{name} is not installed; add it in Agent tools.')
    if kind == 'system_tools':
        if name not in host_readiness.SYSTEM_TOOLS:
            return 'unknown', f'{name} is not a tool this dashboard version manages; update the dashboard.'
        return ('ready', f'{name} is installed.') if host_readiness._tool(name, settings) else ('missing', f'Needs {name}: install it in System tools.')
    if kind == 'checks':
        return ('ready', f'The dashboard runs the {name} check.') if name in pipeline_packs.KNOWN_CHECKS else \
            ('unknown', f'Needs a dashboard that knows the {name} check.')
    if kind == 'providers':
        if saved is None:
            return 'info', f'Uses a {name} key saved in Private credentials when a story needs it.'
        return ('ready', f'Your {name} key is saved.') if name in saved else ('missing', f'Needs your {name} key in Private credentials.')
    return 'info', f'Delivers to {name}; uploading stays your step unless a connector says otherwise.'


def requirements(t, settings=None, saved=None):
    """What a template says it needs and whether this host has it. A template's `agents` are alternatives: one installed is enough."""
    import pipeline_packs
    from version import __version__
    req = t.get('requires', {})
    rows = []
    def add(kind, id_, status, detail):
        rows.append({'kind': kind, 'id': id_, 'status': status, 'detail': detail, 'link': LINKS[kind]})
    if req.get('app_min'):
        newer = pipeline_packs._version_tuple(req['app_min']) > pipeline_packs._version_tuple(__version__)
        add('app', req['app_min'], 'missing' if newer else 'ready', f"Needs dashboard {req['app_min']} or newer." if newer else 'Dashboard version fits.')
    if req.get('agents'):
        found = [tool_status('agents', a, settings) for a in req['agents']]
        status = 'ready' if any(f[0] == 'ready' for f in found) else 'missing' if any(f[0] == 'missing' for f in found) else 'unknown'
        have = [a for a, f in zip(req['agents'], found) if f[0] == 'ready']
        add('agents', ', '.join(req['agents']), status, f"Runs on {', '.join(have)}." if have else f"Needs one of {', '.join(req['agents'])} installed.")
    for kind in ('system_tools', 'checks', 'providers', 'services'):
        for name in req.get(kind, []):
            add(kind, name, *tool_status(kind, name, settings, saved))
    return rows


def load(settings=None):
    """All usable types by id, shipped ones first and the operator's own copies replacing them."""
    found = {}
    for directory in reversed(_dirs(settings)):
        if not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.json")):
            try:
                if path.is_symlink() or path.stat().st_size > MAX_BYTES:
                    continue
                t = json.loads(path.read_text("utf-8"))
            except (OSError, ValueError, UnicodeError):
                continue
            if isinstance(t, dict) and _valid(t) and t["id"] == path.stem:
                found[t["id"]] = t
    return found


def listing(settings=None):
    """Types offered for new plans. Legacy type ids remain readable for existing projects."""
    def needs(t):
        return [r for r in requirements(t, settings) if r['status'] in ('missing', 'unknown')]
    import pipeline_packs
    local = {tid for p in pipeline_packs.installed(settings) if p["source"] for tid in p["manifest"].get("project_types", [])} if settings is not None else set()
    return [{"id": t["id"], "label": t["label"], "summary": t["summary"], "keys": t.get("keys", []), "failure_points": t.get("failure_points", []),
             "human_signoffs": t.get("human_signoffs", []), "visual_checks": t.get("visual_checks", ""),
             "customize": [f["label"] for f in t.get("customize", [])], "needs": needs(t), "local": t["id"] in local} for t in sorted(load(settings).values(), key=lambda t: ({'packaged-app':0,'gcp-hosted-app':1,'local-website':2,'gcp-hosted-website':3,'other':99}.get(t['id'],50),t['label'])) if t["id"] not in LEGACY_TYPES]


GENERAL_GUIDES = ('practices.md', 'security.md', 'readme-and-docs.md')
GUIDE_LABELS = {'practices.md': 'Development practice', 'security.md': 'Application security',
    'readme-and-docs.md': 'Documentation', 'web-app-delivery.md': 'Delivering a hosted web app',
    'packaged-app-delivery.md': 'Delivering a packaged app', 'container-app-delivery.md': 'Local container delivery',
    'website-design-delivery.md': 'Website design', 'website-spacing-and-timing.md': 'Website spacing and timing'}
GUIDANCE_BUDGET = 7000
MEDIA_RULES = ("Generated media is made by the dashboard Media Studio with the operator's fal key, never by an agent. "
               "Use distinct inventory, generation after spend acknowledgement, candidate publication and integration stages; link directly to the project's Media tab. "
               "Website clips start on the cheapest video tier. Check existing candidates before another take.")


def selected_guides(type_id, settings=None):
    """General plus exactly one template. Other/unknown types never import all delivery guides. A pipeline pack's type may replace the general
    (software) guides with its own choice, and may name guides the pack ships."""
    import pipeline_packs
    from standards import GUIDES
    chosen = load(settings).get(type_id or '', {})
    general = pipeline_packs.general_guides_for(type_id or '', settings) if settings is not None and type_id else None
    usable = lambda name: name in GUIDES or (settings is not None and pipeline_packs.guide_path(name, settings) is not None)
    return list(dict.fromkeys(name for name in (*(GENERAL_GUIDES if general is None else general), *chosen.get('guides', [])) if usable(name)))


def guidance_packet(type_id, settings=None):
    """Bounded, deterministic context for consultant and planner, with bytes/hash for inspection.
    All guides share one budget so adding templates never inflates an existing project's prompt.
    """
    import hashlib
    import standards
    names = selected_guides(type_id, settings)
    per_guide = min(1600, GUIDANCE_BUDGET // max(1, len(names)) - 90)
    parts = []
    for name in names:
        text = standards.guide_text(name, getattr(settings, 'data_dir', None), limit=per_guide)
        if text:
            parts.append(f"{GUIDE_LABELS.get(name, name)} [{name}]:\n{text}")
    text = '\n\n'.join(parts)[:GUIDANCE_BUDGET]
    return {'mode': 'general_plus_selected_type', 'project_type': type_id,
            'guides': names, 'text': text, 'bytes': len(text.encode()),
            'sha256': hashlib.sha256(text.encode()).hexdigest()}


def worker_reference(project_id, type_id, settings):
    """On-demand private guide packet; small stable pointer, no full guide repetition per task."""
    import hashlib
    import os
    import tempfile
    packet = guidance_packet(type_id, settings)
    text = packet['text']
    digest = hashlib.sha256(text.encode()).hexdigest()
    folder = Path(settings.data_dir)/'project-ledgers'
    path = folder/f'project-{project_id}-guidance-{digest[:16]}.md'
    out = {k:v for k,v in packet.items() if k != 'text'}
    try:
        folder.mkdir(mode=0o700,parents=True,exist_ok=True)
        if not path.is_file() or path.is_symlink() or path.read_text('utf-8') != text:
            with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=folder,delete=False) as f:
                f.write(text)
                temporary=f.name
            os.replace(temporary,path)
        out['path']=str(path)
    except OSError:
        # Preserve available guidance if a private sidecar is unwritable; do not invent a path.
        out['text']=text
    return out


def consultant_text(settings=None, limit=1300, type_id=None):
    """Only the selected type; an untyped conversation gets a short selector, not all rules."""
    types = load(settings)
    chosen = types.get(type_id or '')
    if not chosen:
        labels = '; '.join(t['label'].split(' (')[0] for t in types.values() if t['id'] not in LEGACY_TYPES)
        return ("Choose one project type: " + labels +
                ". Until selected, load general practices only. Other records which delivery gates apply; do not load every template.")[:limit]
    lines = [f"The operator chose the project type {chosen['label']}. {chosen['summary']}",
             'Meaningful decisions: ' + '; '.join(chosen.get('human_signoffs', [])[:3]) + '.',
             'Known failure: ' + '; '.join(chosen.get('failure_points', [])[:2]),
             'If the goal does not fit this type, suggest another type or Other in the review step.']
    if chosen.get('media_default_tiers'):
        lines.append(MEDIA_RULES)
    return '\n'.join(lines)[:1700]


def media_default_tiers(type_id, settings=None):
    """The quality tier the media panel starts each kind of slot on for a project type. A website's background clips start on the cheapest tier; other types on standard."""
    given = (load(settings).get(type_id or "") or {}).get("media_default_tiers", {})
    return {kind: given.get(kind, "standard") for kind in ("image", "video")}


def suggest(text, settings=None):
    """The type whose patterns match the text most often, or None. A suggestion only: the operator chooses."""
    lowered = (text or "").lower()
    cloud = re.search(r'\b(gcp|google cloud|cloud run|app engine)\b', lowered)
    if cloud and re.search(r'\b(website|static site|landing page)\b', lowered) and 'gcp-hosted-website' in load(settings):
        return 'gcp-hosted-website'
    best, score = None, 0
    for t in load(settings).values():
        if t["id"] in LEGACY_TYPES:
            continue
        n = sum(1 for p in t.get("suggest", []) if re.search(p, lowered))
        if n > score:
            best, score = t["id"], n
    return best if score >= 2 else None


def fill(text, values):
    """Put the project's closed-set settings into template text. A setting with no answer and no default stays visible as unset."""
    return PLACEHOLDER.sub(lambda m: values.get(m.group(1), f"(unset: {m.group(1)})"), text)


def planner_section(type_id, settings=None, values=None):
    """The text added to the planner prompt for a typed project: how to plan it, where it fails, where a person looks and signs off."""
    t = load(settings).get(type_id or "")
    if not t:
        return ""
    if t.get("customize"):
        t = {**t, "planner_text": fill(t["planner_text"], values or {}), "visual_checks": fill(t.get("visual_checks", ""), values or {}),
             "failure_points": [fill(x, values or {}) for x in t.get("failure_points", [])],
             "human_signoffs": [fill(x, values or {}) for x in t.get("human_signoffs", [])]}
    lines = [f"Project type: {t['label']}.", t["planner_text"],
             "Execution readiness is part of the plan. Use the installation facts supplied with this request before assigning a story. An agent story may require only tools available inside its sandbox and may only use the checked-out project workspace. When a repository is selected, the dashboard creates the private repository, clone and setup branch before dispatch; every agent story works in that clone, never in a scratch folder. Split file creation and static checks from runtime verification. Docker/Compose engines, browsers, target hardware, signing, credentials, billing, cloud applies and other host-only actions are human or CI work with a clear prerequisite and acceptance check. Do not put an unavailable tool or privileged host access in an agent story's definition of done.",
             "Known failure points for this type; plan around each one:"]
    lines += [f"- {fp}" for fp in t.get("failure_points", [])]
    if t.get("visual_checks"):
        lines.append("Visual checks: " + t["visual_checks"])
    if t.get("human_signoffs"):
        lines.append("Human sign-offs belong here: " + "; ".join(t["human_signoffs"]) + ".")
    lines.append(NECESSARY_DECISIONS)
    return "\n".join(lines)


# The operator already answered the brief and the template questions by submitting them. A human story that asks them to confirm those
# again costs a stop for nothing, so the planner is told what a human story is for.
NECESSARY_DECISIONS = ("Ask the operator only for decisions that are truly necessary: something only they can decide or supply, a spend, a "
    "publication or send, or an irreversible step. The brief and the template answers are already approved by being submitted: never add a "
    "human story, or a line in one, that asks the operator to confirm or re-approve a fact, number or setting they state. A human story lists "
    "only what is still open, each item as one short question the operator can answer in a line, and says what happens if they leave it as "
    "it is. When nothing is open before work can start, add no human story before the first agent story. Merge sign-offs that fall at the "
    "same point into one story.")


def _text(n, scope="title"):
    """What a check reads. A story's title says what it is for; its description and acceptance say what it will run. Gate checks (has_story, order)
    read the title so a passing mention in a long description is not mistaken for the gate; not_agent_for reads everything because the risky
    command is usually in the description."""
    keys = ("title", "description", "acceptance") if scope == "all" else ("title",)
    text = " ".join(str(n.get(k) or "") for k in keys).lower()
    return text


def _ancestors(by_key, key):
    seen, stack = set(), list(by_key.get(key, {}).get("depends_on", []))
    while stack:
        k = stack.pop()
        if k in seen or k not in by_key:
            continue
        seen.add(k)
        stack.extend(by_key[k].get("depends_on", []))
    return seen


def _who(n, assignee):
    human = n.get("assignee") == "human"
    return human if assignee == "human" else (not human) if assignee == "agent" else True


def browser_execution(node, pattern):
    """Keep positive execution requirements; ignore scoped negation and authored future behavior.
    Role labels never exempt direct browser commands. Mixed author/run instructions still block.
    """
    if node.get('host_action') in {'preview-verify','preview-review'}:
        return False  # Host executor owns rendering; the separate ownership gate still applies.
    author = bool(re.search(r'\b(?:write|author|prepare|create|implement)\b', node.get('title', ''), re.I)
                  and re.search(r'script|verifier|preview', node.get('title', ''), re.I))
    negative = re.compile(r"\b(?:do not|does not|must not|will not|cannot|never|don't|won't|not required to|without (?:running|executing|launching))\b", re.I)
    for field in ('title', 'description', 'acceptance'):
        # A contrast or follow-up command must not inherit an earlier negation.
        for clause in re.split(r'[;\n.!?]|\b(?:but|however|then|also)\b', str(node.get(field) or ''), flags=re.I):
            matches = list(re.finditer(pattern, clause, re.I))
            for match in matches:
                prefix = clause[:match.start()]
                if negative.search(prefix) or re.search(r'\b(?:no\s*|non[- ])$', prefix, re.I):
                    continue
                if field == 'acceptance' and node.get('work_kind') == 'implement' and match.group().lower().startswith('render') and not re.search(r'\b(?:verify|check|assert|open|run|browser|console)\b', clause, re.I):
                    continue  # Desired artifact appearance is judged by the downstream preview.
                # A program subject before the operation describes future script behavior,
                # not the author executing it. A separate imperative remains blocked.
                if author and field != 'title' and re.search(r'\b(?:scripts?|runner|they)\b', prefix, re.I) and not re.search(r'\b(?:and|then)\s+(?:run|launch|execute|take|capture|generate|make)\b', prefix, re.I):
                    continue
                return True
    return False


def check(type_id, nodes, settings=None):
    """Findings for a plan: [{id, severity, message, stories}]. Empty when the plan fits the type or no type is chosen."""
    t = load(settings).get(type_id or "")
    if not t:
        return []
    stories = [n for n in nodes if n.get("kind", "story") == "story"]
    by_key = {n["key"]: n for n in stories if "key" in n}
    findings = []
    for c in t.get("checks", []):
        kind, bad = c["kind"], []
        if kind == "has_story":
            import project_contract
            def role_match(n):
                if c['id'] == 'design-direction-first':
                    return n.get('work_kind') in {'plan','research'} and bool(re.search(r'\b(?:write|create|specify)\b.{0,80}\bdesign\.md\b', n.get('description',''), re.I))
                if c['id'] == 'readme-story':
                    return n.get('work_kind') == 'docs'
                if c['id'] == 'verification-story':
                    return project_contract.static_verification(n)
                return False
            ok = any((role_match(n) or re.search(c["match"], _text(n, c.get("scope", "title")))) and _who(n, c.get("assignee")) for n in stories) if c.get("match") else any(_who(n, c.get("assignee")) for n in stories)
            if not ok:
                findings.append({"id": c["id"], "severity": c.get("severity", "warn"), "message": c["message"], "stories": []})
            continue
        if kind == "not_agent_for":
            bad = [n["key"] for n in stories if n.get("assignee") != "human" and
                   (browser_execution(n, c["match"]) if c['id'] == 'browser-checks-need-a-person' else re.search(c["match"], _text(n, c.get("scope", "all"))))]
        elif kind == "requires_story":
            triggered = any(re.search(c["match"], _text(n, c.get("scope", "all"))) for n in stories)
            ok = any(re.search(c["requires_match"], _text(n, c.get("requires_scope", "title"))) and _who(n, c.get("assignee")) for n in stories)
            if triggered and not ok:
                findings.append({"id": c["id"], "severity": c.get("severity", "warn"), "message": c["message"], "stories": []})
            continue
        elif kind == "order":
            firsts = {n["key"] for n in stories if re.search(c["first"], _text(n, c.get("scope", "title")))}
            for n in stories:
                if re.search(c["then"], _text(n, c.get("scope", "title"))) and _who(n, c.get("assignee")) and n["key"] not in firsts and not (firsts & _ancestors(by_key, n["key"])):
                    bad.append(n["key"])
            if not any(re.search(c["then"], _text(n, c.get("scope", "title"))) and _who(n, c.get("assignee")) for n in stories):
                bad = []         # nothing to order
        if bad:
            findings.append({"id": c["id"], "severity": c.get("severity", "warn"), "message": c["message"], "stories": bad})
    return findings


def blocking_findings(type_id, nodes, settings=None):
    """The small safety subset that must be repaired before dispatch, rather than
    predictably consuming a run on unavailable or privileged host access."""
    return [f for f in check(type_id, nodes, settings) if f["severity"] == "block"]


def check_document(document, settings=None):
    import project_contract
    return check(document.get('project_type'), document.get('nodes', []), settings) + project_contract.findings(document)
