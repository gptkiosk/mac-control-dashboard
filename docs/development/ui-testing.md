# Standard UI preview and sign-off

## Compact template version controls (2026-11-02, unreleased)

Branch `codex/compact-template-selects`, based on 0.6.91. Use the same isolated
template-store fixture/start/stop commands below. It now provides earlier
synthetic versions on all five installed cards and a light/dark preview button;
all activation/install/import requests still return 403. No real template,
project or host state is read or changed.

Checked desktop controls at 2rem (30 CSS pixels with the fixture's root type),
light/dark surfaces, native menu open/Escape dismissal and a 390px layout with
no horizontal overflow. The coarse-pointer CSS retains the standard larger
touch target; a narrow Mac viewport is not a physical touchscreen test.
Screenshots are task-local `compact-template-selects-*-2026-11-02.png`.
No API, provider, prompt or runtime policy change; prompt-size impact is zero.
Paired source/tests/builds and signed release/installation are separate gates.

## New project step styling preview (2026-11-30)

Branch `feat/wizard-polish`, based on fetched main (0.6.95). Same fixture and
start/stop steps as the New project wizard preview below
(`tests/fixtures/new-project.html`); its serial-episode type now carries choice,
number and text settings like a real template.

Checked: the themed project type dropdown open with its options and note, the
Template details step in dark theme (answers block, settings grid, range tags,
themed choice dropdowns closed), and the Extras step in light theme, all at
760px. Not checked in a browser: a choice dropdown open inside the settings
block, phone width, and the Approve step after this change.

## Project path and review steps preview (2026-11-30)

Branch `feat/project-path-wizard`, stacked on `feat/new-project-dialog-clarity`.
Start the fixture server as below and open
`http://127.0.0.1:5193/tests/fixtures/project-path.html`; add
`?state=draft`, `planning`, `planning_failed`, `review` (default), `active`,
`paused` or `complete` to see each stage. It renders the actual Projects view
with one synthetic project; in `review` the plan has one failing standards check
and one story without a scope. Every write returns 403, so nothing is saved,
planned or submitted.

Checked in dark theme at 1200px, `review` state only: the progress line, its
sentence and single next action, the More button, and Review & submit opening on
the failing Checks step. Not checked in a browser: the other states, the open
More menu, light theme and phone width.

## Story editor preview (2026-11-30)

Branch `feat/story-editor-clarity`, stacked on `feat/stories-runs-clarity`. Start
the fixture server as below and open
`http://127.0.0.1:5193/tests/fixtures/project-stories.html?project=2`. It
renders the actual Projects view with one synthetic plan in review: a complete
story, one missing its definition of done and scope, and one new and empty.
Every write returns 403, so nothing is saved, planned or submitted.

Checked in dark theme at 1400px: the not-ready list and its links, the Needs
details marker on map nodes, the editor's field groups, hints and highlighted
empty fields. Not checked in a browser: light theme, phone width, and a
parallel build's integration-story rule.

## Stories & runs preview (2026-11-30)

Branch `feat/stories-runs-clarity`, stacked on `feat/new-project-dialog-clarity`.
Start the fixture server as below and open
`http://127.0.0.1:5193/tests/fixtures/project-stories.html`. It renders the
actual Projects view on the Stories & runs tab with one synthetic active
project: stories in review, failed with an unfinished report, waiting on a
person, running, queued behind others and done, plus a planning task and a
superseded attempt. Every write returns 403, so nothing is retried, accepted or
sent.

Checked in dark theme at 1100px: group order and counts, status chips, the
reason lines, one main action per row and the Other actions menu closed. Not
checked in a browser: light theme, phone width, and opening the menu.

## New project wizard preview (2026-11-30)

Branch `feat/new-project-dialog-clarity`, based on fetched main. From `apps/web`
with Node 22, run `npm run dev -- --config vite.fixtures.config.ts` and open
`http://127.0.0.1:5193/tests/fixtures/new-project.html`; stop only its
foreground process with Ctrl-C. The entry renders the actual Projects view with
three synthetic project types and their intake questions. Every write returns
403 and routes without synthetic data return 404, so nothing is created,
planned or sent; the planner picker therefore shows a fixture notice.

Checked: the four steps and their Needs you / ready states, highlighted required
answers against template-filled settings, setting guidance and ranges, the
missing-items list on the last step, Back/Next, light and dark themes, and the
375px layout with no sideways scroll. Not checked in a browser: reference-image
staging. No API, provider, prompt or runtime policy change.

## 0.6.91 template-store preview (2026-11-02)

Branch `codex/textbook-template-icons`, based on fetched main. From `apps/web`
with Node 22, run `npm run dev -- --config vite.fixtures.config.ts`.
The fixture server has no API proxy and refuses API/health routes with 403.
Open `http://127.0.0.1:5193/tests/fixtures/template-store.html`; stop only its
foreground process with Ctrl-C. This development-only entry renders the actual
store component and packaged icons, not a separate mockup. It supplies eight
synthetic catalog entries and five synthetic installed manifests. Fetch is
restricted to the fixture inventory; installation and every mutation return
403. No API process, auth/native identities, credentials, production database,
collectors, dispatchers or provider calls. Nothing is installed on the host.

Checked: all eight full descriptions, installed-manifest precedence, searching,
distinct textbook/lesson-plan icons and 390px no-sideways-scroll layout. Paired
web suites/type checks/builds and pack validation cover source parity; this is
Mac browser fixture evidence, not physical Pi or signed-package acceptance.
Final merged source and package receipts remain release gates.

For every story that changes a user interface, provide the reviewer a reachable isolated preview as part of the handoff. Do not merely report that a build passed.

Record:

- Exact loopback URL/port and access method, source revision or snapshot, and start/stop commands.
- Separate private test data directory and synthetic accounts/reports/projects. Never copy production databases or credential files.
- Which collector, dispatcher, alerts, external APIs and native runtimes are enabled. Keep execution/provider delivery disabled unless explicitly needed and authorized.
- UI paths/flows tested, meaningful screenshot evidence, known gaps, and whether tests use fixtures, an ARM64 VM or physical hardware.

Check that the chosen port is unused. Never stop or reconfigure another service found by port lookup. Preserve live production dashboards and active jobs. Keep unauthenticated previews on loopback; remote access requires a reviewed authenticated/private route, not a public bind or auth bypass.

Mac and Linux/Pi are separate targets. A temporary Linux ARM64 VM can verify Linux code and UI paths but cannot certify Raspberry Pi OS, GPIO, temperature/throttling or physical-Pi memory/performance. After app testing, explicit operator sign-off and public publication, preserve source/receipts outside the VM and retire temporary previews/VMs. An absent retired preview is normal; bring up a fresh environment only for further requested testing.

The existing report-root settings are MAC_CONTROL_OPS_REPORTS_DIR and MAC_CONTROL_HERMES_REPORTS_DIR. Configure the preview to a synthetic report folder, rather than exposing production reports. A follow-up story adds a clearer install/UI configuration workflow and tests custom runtime-directory defaults for both apps.


## 0.3.0 release fixture preview

Start from the repository root with the API Python:

```sh
python3 scripts/preview-release-features.py --port PORT --data-dir /tmp/PRODUCT-resume/synthetic-release-preview
```

Use port 8813 for MCD and 8814 for RCD (replace PRODUCT with mcd or rcd). Check the port is free first. Open http://127.0.0.1:8813/profile#agent-roles or http://127.0.0.1:8814/profile#agent-tools. Stop the foreground process with Ctrl-C; for a background process record and terminate only its own PID.

This preview serves the current built UI and synthetic accounts, tools, update notices and role assignments. Installer and role previews are read-only; every apply/install/update/rollback action is refused. No collectors, dispatchers, provider calls, native account reads, delivery or real service changes are enabled. Use a fresh build after source changes. Screenshots of these fixtures are evidence of controls and layout, not account or hardware readiness.

## 0.6.69 planning activity preview

The paired web builds render the same `ProjectPlanningProgress` component from existing project pipeline/task state. Review the prominent heading, three stages, task link, queued retry precedence, approval/recovery/ready states and 390px stacked layout. Reduced motion disables the spinner animation. The display adds no prompt fields, model calls or polling.

Implementation preview: `http://127.0.0.1:8900/projects?project=67`, synthetic project 67 only, source `codex/planning-progress` based on v0.6.68 (the signed package names the final merged commit). Start: `/tmp/codex-pipeline-067-venv/bin/python /tmp/069-planning-preview.py --port 8900 --data-dir /tmp/coordinator-069-planning/synthetic-release-preview`. The recorded fixture process is PID 11356; stop only that process after checking its script identity. All mutation routes, dispatchers, native runtimes and provider delivery are disabled. No live project state or secrets were imported. This temporary fixture uses the RCD build on a Mac; paired source/type builds and CI establish MCD coverage, not physical Pi or live planning/provider acceptance.

## 0.6.70 saved-intent and media-plan preview

Use synthetic project/slot data only. Review Plan & setup checks, explicit media workflow stage selection, safe route repair feedback, Media Studio → Not made yet → Edit asset plan, fresh estimate/spend acknowledgement after save and stale-plan conflict handling. Ports8902 (RCD) and8903 (MCD) are isolated implementation fixtures. Start script `/tmp/070-contract-preview.py --product rcd|mcd --port PORT --data-dir /tmp/PRODUCT-070-contract/synthetic-release-preview` with the private preview Python. Only the fixture inventory edit is writable; provider generation, dispatcher, native config, credential access and production state are disabled. Synthetic readiness/price data demonstrates controls, not real account/host readiness. Stop only the recorded fixture PID after checking its script identity. Exact source, PIDs, screenshots and limits belong in the release handoff/receipt; final packages name the merged commit.

## 0.6.74 project packet preview

Review Projects → Workspace → Project packet (freshness badge and reason, counts, Download packet, Copy START-HERE, Rescan source, the published-media option, Start here and Documents folds) and Projects → Import packet… (upload, review, destination, reference-image copy, draft-only acknowledgement). Implementation preview: the RCD web build on `http://127.0.0.1:8916` with a disposable data directory, a synthetic Git workspace with one reference image and `docs/project/architecture.md`, collector, dispatcher and auth disabled, and `HOME` pointed at an empty folder so no native configuration or credentials are read. Checked: Current → Stale after an unreported commit, zip export, import into a draft project with the continuation brief and decision entry, desktop and 375px layouts (no sideways scroll). The preview exposed a concurrent-rebuild race (fixed with a per-project lock and unique temp names, with a test) and a truncated "no Git commit" phrase (fixed). The process was stopped after review. Paired source, type checks and web tests cover MCD; no physical Pi or live provider was used.
