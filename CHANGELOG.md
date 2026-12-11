# Changelog

All notable changes to Mac Control Dashboard (MCD) are listed here, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/). MCD and the Raspberry Pi Control Dashboard (RCD) share
major.minor, so a feature level means the same in both. Release notes on GitHub are generated from
the section of the version being released, and a release cannot be built without one.

Internal operator notes, private hostnames and personal identifiers are omitted by policy.

## [Unreleased]

### Security

- The web app's test tooling now uses glob 14.0.7 and minimatch 11.0.10 (npm overrides), clearing
  four medium advisories. These packages are dev-only and are not in the shipped app.

- The Agent tools panel now installs OpenClaw 2026.12.8 (was 2026.11.12), with its bundled npm raised
  to 12.2.3 and ws to 8.23.2. This clears the high-severity undici and ws advisories in the OpenClaw
  install. The tar advisories remain until npm ships a release built with tar 8: OpenClaw needs npm's
  bundled copy, which cannot be overridden. `scripts/tools/check.py --apply` now keeps a tool's
  `overrides` block when it bumps the pin.

### Changed

- **The footer owner is now Bamcio Ventures LLC.** The standard footer, the signed-out screen and the release information name Bamcio Ventures LLC, the same owner name the other Bamcio products show. Licence text is unchanged.
- **Website templates plan the same owner name.** The shipped local, hosted and legacy website project types now ask the planner to preserve a Bamcio Ventures LLC branded footer.

## [0.6.104] - 2026-12-02

### Fixed

- **A fix story could not see the review it was meant to apply.** A story is given the whole report of each story it depends on, but
  three or more of those shared the room equally, so a report a little over its share was cut to a digest even when the others were a
  line long. The room is now shared by need, so a long report beside short ones arrives whole. A human sign-off between a review and its
  fix also no longer hides the review: the stories behind the sign-off count as direct prerequisites.

## [0.6.103] - 2026-12-02

### Changed

- **The upubhub token hint says where the page is.** upubhub moved Connections from Money to the Write group of its dashboard menu. The push panel, the how-to and the missing-token message now say to open the upubhub dashboard and choose Connections under Write.

## [0.6.102] - 2026-12-01

### Added

- **Save a newsletter issue to upubhub as a draft.** A project that writes one newsletter issue (the Build Notes template, from pack
  0.3.0) now has the upubhub button the class templates have. It uploads the issue's pictures and saves the title, subtitle, preview
  line and text as a draft of your own newsletter. Nothing is published and no email is sent: you open the draft on upubhub, check it,
  and publish it there. Saving again updates the same draft. The button is on the project's upubhub story and stays available after
  that story is done. It needs upubhub 1.61 or newer and a upubhub token saved in Private credentials.

## [0.6.101] - 2026-12-01

### Added

- **Add a picture you made in another tool to a media slot.** Media studio could only fill a slot by generating with fal, so a project whose
  pictures are made in Codex, Antigravity or anything else had no way to bring them in, and its human "generate" story could not be signed
  off. Each picture slot now has **Add a picture you made**: choose a PNG, JPEG or WebP, name the tool, and it becomes a take to accept and
  publish like any other. No provider is called and nothing is spent; the art inventory records the tool you named.
- **Media studio says what made each picture.** Every take and every published file shows the tool and model behind it, for example
  "Made with fal (run by MCD) · fal-ai/nano-banana-2/edit" or "Made with Codex images (made by the operator, added in Media studio)".

### Changed

- **Media studio no longer reads as if fal were the only source.** It states that the Generate buttons always use fal, that the spending
  acknowledgement is about Generate only, and, when the project's template says its art is made elsewhere (for example "Codex images"), it
  says so at the top and points to adding the file. The message that blocks a media story's sign-off now names both ways to fill a slot.

## [0.6.100] - 2026-12-01

### Fixed

- **A story is given the whole report of the story it acts on.** A story that applies a review's findings, such as fixes after a fact-check,
  was sent only a 3,500-character digest of that report with a pointer to the project's ledger file. A sandboxed run cannot open that file,
  so the story stopped with "I can't read the report". A direct prerequisite's report is now carried whole (up to 12,000 characters, the
  most the ledger stores for one entry; several direct prerequisites share 24,000). Earlier stories in the chain are still digests.

## [0.6.99] - 2026-12-01

### Changed

- **Plans start from what work actually took here.** When a plan is made, the planner is now given the learned working times for the
  routes it may choose: one line per agent and model, with a figure for each size class and the number of finished tasks behind it. It is
  told to start each story's estimate from those figures. A route with fewer than three finished tasks is left out, so nothing changes on a
  new installation, and the planner's estimates are still its own: the server does not rewrite them.

## [0.6.98] - 2026-12-01

### Changed
- Every step of **New project** and **Review & submit** has the same finished
  look: a heading, one line of guidance and titled blocks. **Approve and
  submit** lists the Coordinator, the Planner and what you get back, and names
  the Coordinator you chose instead of always saying Hermes. Stories in the
  review are separate blocks with their scope and definition of done in rows.
- The **Project packet** section in Workspace is tidier: what the packet holds
  is shown as four counts, the description is one line, and the documents and
  storage notes fold away.
- Plans ask you for fewer decisions. The planner is told to add a human story
  only for what is still open and truly yours to decide, such as a missing
  detail, a spend or a publication, and never to ask you to confirm facts and
  settings you already gave in the brief or the template questions.
- Time estimates learn from finished work, per model. Once three tasks have
  finished on an agent and model, a waiting task on that route shows the median
  time recent ones actually took instead of the plan's guess, and each finished
  task refines it. Hover the estimate on the Tasks board, or open the task, to
  see how many tasks it was learned from and what the plan said.

### Fixed
- **Review & submit** names the Coordinator the project uses instead of the
  app's assigned one when the project chose its own.

## [0.6.97] - 2026-12-01

### Fixed
- A failed plan's **What the routes said** list covers only the latest attempt.
  It used to repeat answers from before you last started or retried planning,
  so a problem you had already fixed still appeared. A route the route policy
  refused before it started is left out as well, because it never ran.

## [0.6.96] - 2026-11-30

### Changed
- The Coordinator route can be chosen. **Project routes** (Change…) and the
  planning options in **New project** have a Coordinator picker beside the
  Planner, so a project can run its Coordinator on a membership model such as
  Claude Haiku instead of the assigned Coordinator agent's own model. Automatic
  keeps the app's Coordinator.
- Coordinator work may run on a membership route as well as on the assigned
  Coordinator agent. A free or paid route on another agent is still refused,
  and a policy that turns memberships off for the Coordinator still applies.
  When the Coordinator's own model is not allowed or was withdrawn, the
  low-cost membership models (Claude Haiku, Codex Luna) are tried first.
- The **New project** steps are tidier. Template details is split into **Your
  answers** and **Template settings**, each setting shows its purpose above the
  control and its allowed range as a small tag, and short number settings sit
  side by side. Step introductions are one line each.
- Choice settings and the project type picker use the dashboard's own dropdown
  instead of the browser's, so they match the theme and show a type's
  "Local, unvetted" note under its name.
- Reference images and planning options on the Extras step are grouped in their
  own blocks.

### Fixed
- Planning no longer keeps failing on a free model its provider has withdrawn.
  `thinkingmachines/inkling:free` is no longer offered for free and is removed
  from the built-in free models. When a provider answers that a free model is
  no longer free, the dashboard stops trying that route for two weeks, moves the
  Coordinator to another allowed route, and lists the route as hidden with that
  reason.
- A failed plan says why on its planning card: one line per route that was
  tried, with what the provider answered, instead of only "Needs attention".
- Reference images in **New project** can be added in more than one go. Picking
  files again used to replace the earlier selection. There is now a **Choose
  images** button and a drop area, each pick adds to the list, and a repeat, a
  non-image or an oversized image is named and left out.
- Agent tools: installing or updating Hermes no longer fails on the Mac with
  `ERR_PNPM_STORE_DIR_OPEN_OPERATION_LOCK`. Hermes builds its apps with pnpm 12, which keeps
  its store lock files in `/tmp` unless `XDG_RUNTIME_DIR` names a private folder, and the
  installer restrictions refuse writes to `/tmp`. Installers now get a private runtime folder
  inside the managed tools folder; the restrictions themselves are unchanged.
- Agent tools: a failed install or update now reports the installer's first error line
  together with its last lines, instead of only the last lines.

## [0.6.95] - 2026-11-30

### Changed
- **New project** is now a short step-by-step form: Basics, Template details,
  Extras and options, then Approve and submit. Each step shows whether it needs
  you. Answers and settings a template already fills in are shown for editing
  but can be passed with Next; only what you still have to give is highlighted.
- Template settings show the template's own guidance and the allowed range, and
  required fields are marked the same way throughout the form.
- The submit step lists what is still missing, with links to the step that
  needs it, instead of reporting it after a failed click. Submit stays disabled
  until that list is empty.
- Staged reference images are listed and can be removed before submitting, and
  the planning options show their current values in one line.
- Every project shows where it stands on one line (Brief, Plan, Review and
  approve, Work runs, Done) with a sentence on what is happening and the single
  next action as one button. The project's other actions moved from the heading
  into a **More** menu; **Save revision** stays in the heading.
- **Review & submit** and the planning request are short steps: Summary, Checks,
  Stories, Approve (planning has two). It opens on Checks when the standards
  check fails, lists stories missing a scope or definition of done first, and
  the last step says what still stops submission. The approvals are unchanged.
- **Stories & runs** groups a project's stories by what to look at first: Needs
  you, Running, In review, Waiting, then Done, with a one-line count at the top.
  Planning tasks and attempts replaced by a replan are folded away below.
- Each story shows a colored status chip and, where there is one, the reason it
  is waiting or was reported unfinished. A row keeps one main action; rarer ones
  (retry on another route, rerun, accept anyway) are under **Other actions**.
- The story editor on the planning map groups its fields under What to do, How
  it is checked, Who runs it and Order, with a short hint on instructions,
  definition of done and scope.
- A plan that is still being edited says which stories are not ready to submit
  and what each is missing, with a link to the story. Those stories are marked
  **Needs details** on the map and the empty fields are highlighted in the
  editor, instead of the gap being reported only when you submit.

### Fixed
- Pressing Escape or clicking outside **New project** no longer discards a form
  you have started without asking. Cancel still closes it at once.
- Usage on Claude Fable 5.2 and GPT-6.1 Terra is priced. Both were missing from
  the price catalog, so the Agents page left their records out of the API
  equivalent and reported them as unpriced. Rates are the providers' published
  standard prices as checked on 2026-11-30. GPT-6.1 Terra requests above
  272,000 input tokens use its long-context rates (2x input and cache, 1.5x
  output for the whole request), as its model page states.

## [0.6.94] - 2026-11-30

### Changed
- **Refreshed Agent tools catalog (`tool_catalog.json` & lockfiles).** Updated pinned versions and hash-locked dependencies so Settings → Agent tools offers current upgrades: Claude Code `2.1.299 → 2.1.332`, Codex `0.162.1 → 0.172.0`, OpenClaw `2026.10.6 → 2026.11.12`, Hermes `0.22.0 → 0.23.5`, Grok Build `1.0.52 → 1.0.96`, Playwright `1.64.1 → 1.65.1`, and managed Node.js `24.22.1 → 24.22.3`.
- Updated `scripts/tools/check.py` to check `agy` against its official Google Cloud Storage manifest instead of falling back to Hermes.

### Fixed
- Tightened the Template store icon `LOCAL` / `STORE` ribbon sizing so the full label fits cleanly on 48×48 icons without truncating.

## [0.6.93] - 2026-11-30

### Added
- **Google Antigravity CLI (`agy`) & Google AI Pro subscription.** Added `agy` as a subscription-billed coding agent across tasks, chat, project story pipelines, fallback routes, route policy, Setup checks, and Agent tools (pinned `1.5.20` official Google Cloud Storage archives with SHA-256 verification for `darwin-arm64` and `linux-arm64`, `agy --version` health check, and live-verified `stream-json` parsing in `--sandbox` mode).
- **Bundled pack reference images (`references/`).** Pipeline packs can now include up to 12 reference images (PNG, JPEG, WebP, or GIF, up to 2 MB each, magic-byte verified) that automatically seed into `<project>/media/references/` when a project is created with that template.
- **Newsletter store icon & Store/Local icon badges.** Added a store icon and Publishing category for `newsletter-issue`, upgraded custom template fallback tiles to a store-style gradient, and added a visual `Store` vs `Local` ribbon badge across every template icon in the Template store.
- Docs: a proposal for PEA companion access (`docs/development/pea-companion.md`). No application change.

## [0.6.92] - 2026-11-17

### Changed
- The sign-in page has a centered layout with the standard "Continue with Google"
  button, so it is clear a Google account is used before leaving the dashboard.
- Template-store version pickers use compact card-level spacing and corners
  instead of full-size form styling. Native keyboard behavior and the larger
  coarse-pointer touch target stay unchanged.
- Updated API and web build dependencies, and pinned patched OpenClaw runtime
  dependencies for the managed OpenClaw tool.

### Fixed
- The sign-in page footer shows the current year instead of unrendered template text.

## [0.6.91] - 2026-11-02

### Added
- Dedicated textbook and lesson-plan icons in the Template store, matching the
  existing illustrated class icon. All three use the Teaching category.

### Changed
- Installed template cards show their full descriptions, preferring the installed
  manifest rather than implying a newer pack is already in use. Descriptions
  remain searchable when the catalog is offline; available descriptions are no
  longer cut off after three lines. Packs supply their own updated copy.

## [0.6.90] - 2026-11-01

### Added
- **Push to upubhub.** The upubhub class, textbook and lesson-plan templates can send their finished package to upubhub.com (1.41 or newer) through its publish API, from the project's push story once your final sign-off is done. The textbook and lesson plans arrive as private works and a class as an invite-only, free class with one assignment per lesson, its discussion topics and assessment settings. Nothing is published; pushing again updates the same items. It needs a upubhub token with **Also allow pushing classes**, saved in Private credentials as upubhub; the token goes only to upubhub and never into the project, its notes or the push record. `MAC_CONTROL_UPUBHUB_URL` points it at a local upubhub for testing.
- **Import a template** in the Template store: try a template you made, or one someone sent you, from a `.zip` or `.tar.gz`. It is unvetted (the store's scan and review did not run), you accept the risk first, and it must still be data only within the store's limits. It cannot use a store or built-in id, is marked **Local, unvetted** in the store and the project type picker, and never gets store updates.
- **Update all** in the Template store, **What's new** on each update (a template's new optional `changes` text), and a count of waiting updates on the Template store tab.
- **Switch versions:** earlier versions of a template stay on this host; pick one under Version on its card to go back after an update.
- Help topics for the Template store and for pushing to upubhub.

### Changed
- The course package check knows a textbook-only and a lesson-plan-only package (`kind` in course.json), and accepts `hand_crafted` when the template's content source is your own files, so your writing is not labelled as AI-made.

## [0.6.89] - 2026-10-31

### Changed
- The template store has its own Settings tab, **Template store**, laid out like an app store: installed templates on top, available ones below as cards with an icon, a category, the summary, Official or Community and the version, and Add, Update or Remove on the card. What a template needs and the settings you choose show on its card; nothing opens a pop-up. A search box filters both lists, and the tools templates use are listed underneath. Old links to the store open the new tab.

### Added
- Icons for the six built-in templates. Icons are image files named after the template id; a template without one, such as a new community template, shows a two-letter placeholder. See `docs/configuration/template-store-icons.md`.

## [0.6.88] - 2026-10-31

### Added
- Template settings (template format 1.0): a project type can declare typed `customize` fields (numbers, choices, yes/no and short text) as its only editable part. The intake form shows them as controls, the consultant chat fills only them, and free text reaches the planner as labelled data, never as instructions. A type can also list what it `requires`; the type picker and readiness checks name anything this host lacks.
- Template store in Settings → Installs & updates (was Pipeline packs): the chosen template shows whether it is Official or Community and by whom, the settings you choose, and anything this host lacks with a link to fix it; a template that needs a newer dashboard cannot be added. A new Tools tab lists the agents, system tools, providers, checks and services a template may require, from the signed store release, and whether this host has each.
- The five offered built-in project types now use template settings and list their requirements, and are also published in the template store as Official templates (the bundled copy stays for offline use). Their questions keep the same ids, so saved answers stay valid; the website types gain a Media source choice.
- Template rehearsal (`apps/api/rehearsal.py`): builds the planner's real prompt for a template example without a project, and judges a planner's answer with the dashboard's own plan validation, the template's plan checks and the example's expectations. The template store's rehearsal gate runs it; it never calls a model itself.
- Class codes for course packs: the `course-package` check accepts a `code` in `course.json` only in the form `SUBJ:LL-Class name` (for example `MATH:07-Forces and Motion`), and only the code the project's subject, level and class name settings give.

### Changed
- Release packages are built on GitHub's macOS 15 runners; the macOS 14 images retire on November 2, 2026. The package contents are the same: Python dependencies are still installed on your Mac from the locked list.

## [0.6.87] - 2026-10-30

### Added
- Pipeline packs in Settings → Installs & updates: optional, data-only project types and format guides for one kind of deliverable, added from a dropdown. Packs come from the signed `gptkiosk/dashboard-pipeline-packs` release (index signed with the dashboard release key, each archive checked against it) and never run code. A pack for a service waits for that service's credential, and a upubhub.com token can now be saved in Private credentials.
- The `course-package` check for pipeline packs: a pack's course project must pass it before its "Verify course package files" story is accepted. It checks the course/ folder against upubhub's own limits (section headings, topic anchors, 12 topics and 60,000 characters per lesson, assessment settings, credits and licences, published images, UPLOAD.md) and lists every problem at once.
- Project totals on the project page: agent and elapsed time, tokens in, out and cached, and every agent and model used, across all of a project's tasks including planning. Cost is shown as actual (membership and free-model runs at $0, API runs at their reported or derived cost) next to the same work at API rates, and both include the Media studio's fal estimate for the project's images.

### Fixed
- Republishing a still now also updates the project's own media records: any JSON file in `media/` (other than the dashboard's own) that names the published image or its width-named copies gets their new sha256, size and dimensions, and the old hashes of those files and of the generation source are replaced wherever they appear. The pilot's `media/derivatives.json` kept the old hashes, so its own art check failed after a republish. The publish note names the files updated.

## [0.6.86] - 2026-10-29

### Fixed
- Start preview on host could run the project's verifier instead, which stops its own server, so Open remote preview never appeared. The dashboard now says when Start leaves no running preview and quotes the script contract, reads a JSON `.preview/preview.state` (with a 40- or 64-character `sha` or `source_sha`, and `status`), and treats a stopped status as not running. Stories in a plan with preview actions are given the exact `verify`/`serve`/`stop` contract, and a passing verify in such a plan also runs Start and Stop once, so a script that cannot serve fails at verify instead of at review. Script output now goes to files, so a server left running in the background cannot hang the action.

## [0.6.85] - 2026-10-29

### Added
- Playwright browser checks in Agent tools: the pinned Playwright package plus the Chromium build it pins, installed into the dashboard's own folder (about 600 MB). Stories can take screenshots at phone, tablet and desktop sizes for visual polish. Agents and preview actions get `NODE_PATH` and `PLAYWRIGHT_BROWSERS_PATH`, Claude stories may run `playwright screenshot` and `playwright pdf`, and the planner is told how to load it.

### Fixed
- 0.6.84 began reading reports that start with "Story incomplete:" as unfinished, and applied that to stories already accepted, so every story after one of them was silently refused (the pilot's preview verifier could not run). An accepted handoff now stands; the stricter reading applies only to reports not yet accepted. The host preview panel also asks the server whether the action would be refused, and says why next to a disabled button.
- The host preview panel says when the last verifier run happened, so a result from before an update is not taken for a new one.
- On a laptop-width window the task list was wider than its panel, so the Last run column and its buttons (such as Record decision) were cut off at the edge. Narrower panels now drop Due date, then Estimate and Priority, which stay in the task's detail panel. Phones keep their own layout.

## [0.6.84] - 2026-10-29

### Fixed
- Codex runs showed "not reported" for the model and cost, because the Codex CLI reports only token counts. A run's detail now fills both in, marked **(derived)**: the model MCD asked for, and the token counts priced at the catalog's API rates for that model (hover for the basis). This works for any agent that reports tokens but no price, when the catalog lists the model. Derived values are display-only; spending caps and the billing receipts still see only what the agent reported.
- Media stories are no longer asked for again when the media is already done. If every required slot is already made or published in Media studio when a human generate or publish story comes up, MCD records it as done, says so in the handoff, and moves on.
- A published picture can be changed. Under More, Revise prompt… edits its prompt and Regenerate… actually regenerates; before, Regenerate was refused. New takes wait for your decision and replace the published file only when you accept one, and the site's width-named copies are re-made from it.
- The host preview verifier finds Node.js from Agent tools. It used to run on the service's bare PATH and fail with `No such file or directory: 'node'`. A failed verifier now says so in the panel, and its story can't be accepted until the verifier passes.
- The Media studio showed "No media slots yet" when a project's `media/slots.json` existed but was rejected, so the slots a story wrote were invisible with no reason given. It now says why the file cannot be used, and it checks again each time you open the tab.
- No story was told the `media/slots.json` format, so the pilot's media inventory story invented its own keys (`id`, `type`) and listed more than four references, and the studio rejected the whole file. Stories in a project that generates media now get the exact format, and the project packet's media page repeats it. Cost estimates are named as the Media studio's job, not the story's.
- A report that opened with "Story incomplete:" was taken as finished and its handoff accepted automatically. That wording now counts as unfinished work.

## [0.6.83] - 2026-10-28

### Fixed

- A story accepted with **Accept anyway…** still held back the stories that depend on it. It showed as done, but the prerequisite check still required a clean successful run, so the next story stayed queued and never started. The check now honors an Accept anyway handoff for the run it names. Seen on the pilot, where the design story waited behind the accepted readiness story.
- An approved output plan kept blocking updates after its continuation run finished. The plan run still counted as "waiting on a human decision" while the story waited in review, and there was no control to clear it. The update check now ignores a wait that a later finished run of the same story replaced, and Housekeeping offers to mark such a run superseded. Seen on the pilot's readiness story.
- **Accept anyway…** in a task's panel refused a story in review with "The task changed. Refresh before accepting it." because a last-moment check still allowed only failed stories. It now accepts the same stories the server does. A reason shorter than ten characters now says so instead of doing nothing.

## [0.6.82] - 2026-10-28

### Fixed

- A story could get stuck with no way forward. An approved read-only continuation that finished but still reported unfinished work waited in review: **Approve handoff** refused it, and **Accept anyway** was offered only on failed stories, so its button was missing although its explanation showed. **Accept anyway…** is now offered on such a story too, in Stories & runs and on the board, and the Approve handoff refusal names it. Seen in the pilot's readiness story.
- A read-only story could not see the setup facts the dashboard already knows, so a readiness story reported membership quota and browser capture as "unverified" and asked to stop. Each story now gets the dashboard's setup check results. It is also told that quota is checked when a run starts and that preview evidence comes from the dashboard's own preview actions, so neither is a blocker.
- A read-only story is now told that its final report is the deliverable, saved as a Markdown file when you approve it. Before, the pilot's readiness story tried to write a notes file and reported itself incomplete.
- The plan check warns (`read-story-writes`) when a read-only story's acceptance asks for files or records it cannot write. The planner is told to word such acceptance as what the report states.

## [0.6.81] - 2026-10-28

### Changed

- Plans with generated artwork no longer hold back build work until the art is published. The planner is told that only integration and final verification wait for published media. The plan check warns (`media-wait`) when an agent build story depends directly on a publish step but does not use the art, so pages and code proceed while you decide the artwork. Seen in the RCD pilot: the site shell waited for all six scene illustrations.
- After **Start planning**, the page scrolls the planning progress to right under the project header and focuses it, so the click shows a response at once. While the request is sent, the button reads "Starting planning…" (or "Submitting…" when submitting a revision). Before, the progress appeared below Project settings, off screen on smaller windows.

### Fixed

- The planning progress said the Coordinator checks the plan, but with the planner on Automatic the planner the Coordinator picked does that review. "Check the plan" now says who reviews it, and each step names the route it ran on (for example Hermes · google/gemini-2.5-flash, then Codex · gpt-6.1-sol).
- The Planner row in Project settings was missing the space after "Planner".

## [0.6.80] - 2026-10-27

### Fixed

- A project whose planner is **Automatic** now plans with the **Planner** default from AI & models → Defaults first, when the policy allows it. Before, Automatic ignored that default and picked from a built-in membership list.
- **Project settings** says where the planner comes from: "· set for this project" or "· app default". A project's own planner that the policy does not allow gets a **Use app default** button, and the Plan button reads "Plan (app default planner)" on Automatic. Before, a planner saved in an older revision (such as Hermes · openrouter/free) silently overrode the app default.

## [0.6.79] - 2026-10-27

### Changed

- Settings has four tabs: **General** (appearance, workspace, Discord, credentials), **AI & models**, **Installs & updates** and **Maintenance**. AI & models, formerly Models & providers, holds everything about models on one page:
  - **Start from** and **Cost classes**.
  - **Coordinator**, with the paid switch, the model, Agent roles and Coordinator setup. Setup is folded away once it is done.
  - **Defaults**, including the story preference for new projects.
  - **Accounts**. **Billing & rates** opens here instead of on the Agents page, which now links to it.
  - A collapsed **Advanced** section with providers, runtimes, prices to review and Model recovery. It opens by itself when something in it is in use.

  Old links (`#agent-roles`, `#route-recovery`, `#coordinator-bootstrap`, `/agents?action=billing` and so on) still land in the right place, and no saved setting moved.
- Each project has a **Project settings** panel: routes (Coordinator, planner, stories, with Change…), the story preference, Build in parallel, and Model lock while stories run. Narrowing the app policy for one project is under Advanced in Change…, closed unless the project already narrows it. The brief keeps only what describes the work.
- **Default AI** moved from Settings → Preferences into Models & providers. New chat and the project consultant start on its **Chat** default, and New task on its **Tasks** default. On the first start of this version, a Default AI someone changed from the stock Hermes · openrouter/free becomes both defaults, once. Settings now points to Models & providers instead.

### Fixed

- On a slow host (seen on a Raspberry Pi running RCD), the project route strip kept showing "Coordinator …" and the dashboard's CPU stayed at 100%. The project page polls every three seconds and hands the strip an equal copy of the policy each time, and the strip asked for a new route preview on every copy. Each preview took longer than three seconds on a Pi, so requests piled up. The strip now asks again only when the project or its policy really changes, and it ignores replies for older choices.
- **Review planning request** now shows the Coordinator model next to the planner. It names what stops either one when the policy does not allow it, and **Start planning** stays off until that is fixed. Before, the Coordinator was not shown, and a refused route only appeared after the request was sent.
- Route lists are about 30 times cheaper to build. The Hermes and OpenClaw configurations are parsed once per file version instead of once per route. The billing settings are read once per request. The catalog is built once per request for all the features a page asks about. With a 444-model OpenRouter list, the Coordinator, planner and story lists took 0.62 s on a Mac and now take 0.02 s.

## [0.6.78] - 2026-10-27

### Added

- Models & providers has a **Coordinator** section. **Allow paid API for the Coordinator** lets Hermes use paid models without allowing paid API for anything else, and **Coordinator model** picks the one to use. With every provider open, the paid models of the common providers are listed. It warns when only one Coordinator model is allowed. The Single provider preset turns the switch on, and the switch no longer changes which preset the page shows.

### Changed

- Planning asks for paid-planning approval when the Coordinator model's price was never reviewed, since that model counts as paid API when its run starts. Before, only a model reviewed as paid needed it.

### Fixed

- Route menus show the full route (for example "Hermes · anthropic/claude-sonnet-5-5"). Before, every Hermes or OpenClaw row read just "Hermes", so models could not be told apart. Each route's provider, cost and reliability now appear once, in the menu, instead of again on a line below it.

## [0.6.77] - 2026-10-27

### Fixed

- The project route strip showed the saved revision's routes under the heading of unsaved project choices, so a narrowing looked applied (with the Coordinator still on `openrouter/free`) before it was saved. The strip and **Change…** now preview what the current choices allow (`POST /api/routes/preview`, which saves nothing), and the strip says "not saved" until you save.
- **Change…** now shows the Coordinator. It explains that Hermes reaches models only through free or paid API, and warns before saving when the choices leave it no allowed model. The dialog adds **Also offer free models from any provider** and **Paid API for the Coordinator only**. The second is offered only when the app policy allows paid API for the Coordinator, and the reason shows when it is off.
- The Plan button names the planner, for example "Plan (Codex planner)", instead of "Plan with Hermes"; "Revise plan with Hermes…" is now "Revise plan…".

## [0.6.76] - 2026-10-27

### Added

- Settings → **Models & providers**: one route policy decides which providers, runtimes, models and cost classes (membership, free, paid API) the Coordinator, planner, stories, chat and tasks may use. It has presets: Memberships (recommended); Single provider…, which can allow paid API for the Coordinator only; Free only, with a reliability warning; and Custom. It also sets default routes and shows a summary of what each feature can use now. Every route menu (new project, story editor, chat, new task, finding tasks) lists only what the policy allows, with provider, cost class and recent reliability, and can show hidden routes with the reason. When nothing is allowed, the message names the nearest route and what stops it. `GET /api/routes?feature=…` serves the same lists. See [Models & providers](docs/configuration/route-policy.md).
- Each project shows its routes at the top (policy in force, Coordinator, planner, story default). **Change…** picks the planner and can narrow the policy for that project. A project can only narrow the app policy, and starts as "Same as app". The planner fields left the brief panel.
- An installation can lock the app with a managed policy file (`MAC_CONTROL_MANAGED_ROUTE_POLICY`), for example Grok Build only. Nothing in the app can widen it, and an unreadable file allows nothing. Agent tools, the Setup wizard and Billing & rates leave out the runtimes it removes and say which are hidden.
- **Prices to review** on Models & providers: routes whose price was never reviewed (they count as paid API when a run starts) can be recorded as paid API, or as free when the model is listed at no cost. A review can be cleared. Installation-configured route classes still take precedence.
- Help: a "Choose which providers and models the app uses" guide.

### Changed

- The route policy is enforced. Planning uses only the Coordinator model and planner routes it allows. The automatic planner also considers allowed memberships such as Grok Build, and the planner sees only allowed story routes. Submission is blocked by a story route outside the policy; a backup route outside it is only a warning. Route all stories refuses such a route, and chat refuses it up front. Every run is checked against the current policy just before it starts (`ROUTE_POLICY`), and failure mining and route reliability count that refusal as policy, not as a route failure.
- Membership routes are always preferred, then free models. Paid API, including a route whose price was never reviewed, is the last resort and still needs approval per plan or task. A Coordinator model that bills API usage now needs paid-planning approval. Model recovery shows the cost classes and links to Models & providers instead of having its own switches.

### Removed

- The free-only setting (`MAC_CONTROL_DISPATCH_FREE_ONLY`) and the two "Allow … in free only" switches. On the first start, they are read once to write the first app policy with the same cost classes. MCD, which was not free-only by default, keeps paid API on, with approval per plan or task.

## [0.6.75] - 2026-10-26

### Changed

- Project stories now wait on the same prerequisite gate as RCD. A prerequisite counts as finished only when its latest run succeeded and that run's handoff was accepted (a human story needs its recorded decision), so a card dragged to Done or a stale handoff no longer releases dependents. Blockers are checked through the whole approved plan, including edges missing from the board, and each project task lists them with a reason in `blocked_reasons`. Dispatch, output continuation, story acceptance and automatic handoff all use this gate.

### Fixed

- Reference-first artwork checks now recognise briefs that say a character reference comes *then* the scenes (for example "one approved heroine reference, then paired illustrations"), "once the character reference is approved" or "next". Such plans must use separate reference and scene passes before submission. Previously only "first", "before" or "followed by" triggered the rule.
- Project packets for folders without Git (scratch projects) now track freshness by file path, size and time instead of reporting Unknown. A folder that is missing or too large to list in time still reports Unknown with the reason.

## [0.6.74] - 2026-10-26

### Added

- Project packets: every project keeps a versioned continuation packet (`bamcio.project-packet/1`) in the app's private data folder, never in the workspace. It holds a start-here document, brief, source map, configuration variable names, state, decisions, evidence, media and a redacted ledger, and shows whether the workspace changed since the last recorded handoff. Projects → Workspace downloads it as a zip with `docs/project/` and reference images (published media optional). **Import packet…** validates a packet and creates a continuation draft only; tasks, approvals, routes, grants and spending decisions never carry over. Copy handoff, story context and the Coordinator/Discord `packet` read point to it. Planner role pack 27 asks stories to keep `docs/project/` current (about 350 bytes per story prompt, 259 bytes in the planner prompt).

### Fixed

- Projects → Workspace, Copy handoff and the paired Discord `workspace` read failed for submitted projects. The shared workspace view called a dependency helper MCD did not have.

## [0.6.73] - 2026-10-26

### Fixed

- Planning JSON rejects duplicate keys, including dependency and route fields, instead of silently keeping the last value. Non-finite numbers are refused as well.
- Website checks distinguish static verification from script preparation, recognize verification titles in either word order, and avoid treating scoped non-browser checks or future script behavior as agent browser execution. Positive browser execution still requires its approved host or human route; fixed preview actions cannot be assigned to a coding agent.
- New proposals receive unambiguous media/static role labels without changing their graph, scope or routes. Reference-first artwork uses explicit reference and scene passes, with publication dependencies checked before generation and final integration.
- Reference-first media approval verifies the declared inventory batch instead of waiting for future scenes. Scene generation requires the published reference and its exact reference paths before provider requests; empty published files do not count as evidence.
- Bounded classification repairs preserve the original proposal and accept only listed field patches; they cannot replace nodes, dependencies, routes or scope. Other repairs can read their previous response from a private sidecar instead of redrafting blindly. Existing route, retry, spending and submission approvals remain in force.

## [0.6.72] - 2026-10-25

### Changed

- Includes the task-matched Coordinator, independent planning/review, bounded replan context and semantic website-plan checks prepared for 0.6.71, with dated OpenRouter/LiteLLM model evidence and unchanged route/billing approvals.

### Fixed

- Project planning choices use a padded section with consistent type, paragraph spacing and a separate wrapping help-link row. The selected planner is shown once, using readable labels instead of raw configuration text.

## [0.6.71] - 2026-10-25

### Changed

- The model slider is a provider-neutral capability/cost threshold. Coordinator guidance matches task specialty, complexity, risk, tools and vision to dated model facts, local outcomes, latency and membership versus API costs.
- New projects use automatic planning independently of the story slider, with focused/general membership candidates and bounded retries on approved routes. Automatic plan review uses the selected planner rather than returning the map to a weaker default.
- Model profiles accept normalized, dated API observations from multiple sources and provide a fixed public LiteLLM reference refresh alongside the OpenRouter snapshot. Conflicting metrics, benchmark scales and environments stay visible; billing and routes never change on refresh.
- Model profiles show sourced routing classes separately from benchmark rankings and local run results. Replanning sends a bounded prior-map summary instead of repeating the full source document; the complete source remains available for cancellation.

### Fixed

- Current website plans reject unrequested form/container/CI scope, missing agent preview-script preparation and implementation work omitted from final verification. Returned semantic defects use the existing bounded repair and approved-route escalation flow.
- Generated-media instructions require approved character references before paired scenes. Project brief sidecars are refreshed even for short briefs, preventing stale content when deleted project IDs are reused.

## [0.6.70] - 2026-10-25

### Changed

- Website plans follow saved scope and story-model preferences instead of adding generic forms, backend, container or CI work. Generated artwork uses distinct inventory, dashboard fal.ai generation, publication and integration stages with checked dependencies and file evidence before acceptance.
- Coordinator plan/setup checks are shared across web and paired Hermes. Safe saved-route and write-mode corrections create an editable revision; missing runtime, provider, repository and preview prerequisites have direct app setup links and block dependent dispatch.
- Media Studio can edit an ungenerated asset's prompt, purpose, theme, display dimensions, resolution and video duration. Edits use stale-plan protection, preserve asset identities/references, refresh estimates and require renewed spend confirmation.

### Fixed

- Selecting or publishing candidates no longer counts as a missing generation task. An explicitly generated-media workflow cannot complete its media decisions on placeholders or skipped required assets.


## [0.6.69] - 2026-10-25

### Changed

- Project planning now has a prominent progress panel with an activity spinner, actual coordinator stages, queued/running/approval states and a direct task-log link. The empty story counter stays hidden until dispatch finishes.
- Planning progress respects reduced motion, works on narrow screens and stops animating when planning needs attention or the map is ready. It uses existing status polling without additional model calls or prompt context.


## [0.6.68] - 2026-10-25

### Added

- New projects ask a few questions matched to the selected template, with optional details and a complete-brief path. Answers remain editable project facts and follow the plan into relevant task context.
- Project chat and paired Hermes use the same template intake questions, reuse prior answers and prepare a compact summary for review. Media and cloud preferences never authorize charges.
- Reference images can be attached during intake and upload before planning; a failed upload leaves a saved draft instead of starting an incomplete plan.

### Fixed

- Installable packages now include the project template files. Packaging refuses a release that omits the five built-in templates.


## [0.6.67] - 2026-10-25

### Added

- Project Workspace shows host-local Git state, recent handoffs and next work, with a compact handoff for native coding apps.
- External-work reservations block overlapping task/chat dispatch until a reported handoff releases the checkout. Paired Discord supports the same reservation/handoff services.
- Existing-repository intake maps tracked source, dependency manifests, documentation and configuration names without running repository scripts or returning secret values.

### Fixed

- Coordinator context now loads general guidance plus one project type; workers read a private hashed guide packet on demand and omit unrelated story tails.
- Web, native MCP and paired Discord share bounded type/context/model/status reads with ownership checks. Discord intake preserves project type.
- Model guidance includes fresh sourced notes for configured candidates and reports provider snapshot freshness. External benchmark integration remains separately configured.

- Website Property plans now require linked media inventory, MCD Media Studio generation and publish, asset integration, and preview evidence before visual approval.
- Superseded untouched stories stay in the project ledger but leave active task boards and cannot be approved, retried, or edited.
- Website preview guidance now uses dashboard host actions and the authenticated remote proxy, without host terminal, SSH, Tailscale, or port forwarding steps.


## [0.6.66] - 2026-10-24

### Fixed

- **Human preview stories find nested approved checkouts.** Dashboard-managed previews now resolve the verifier for operator-owned stories without requiring a terminal or SSH.


## [0.6.65] - 2026-10-24

### Fixed

- **Dashboard previews resolve from the story workspace.** A preview story whose project is checked out inside the approved workspace now finds its verifier and shows host controls; configuration failures show an actionable panel instead of disappearing.


## [0.6.64] - 2026-10-24

### Fixed

- **Replanned dashboard preview stories open their host controls.** Persistent preview titles produced by existing replans now resolve to the approved dashboard review action, so the task shows host start, remote open, stop, and output controls without requiring a manual host command.

## [0.6.63] - 2026-10-24

### Added

- **Remote project previews run from the dashboard.** Approved preview stories now provide host-side verifier, start, stop and authenticated remote-open controls with live output, rather than asking a remote operator to run a shell command. Every action records its command, output, process state and commit for handoff review.

### Changed

- **Project planners create structured preview actions.** Website and screen-bearing project templates mark verifier and review stories for the dashboard host action flow. Previews remain loopback-only; the dashboard proxies the selected preview after operator authentication.

## [0.6.62] - 2026-10-24

### Fixed

- **The CSS check's usage example is corrected.** 0.6.61 showed `csstree-validator styles src`, but the tool takes one path per call, so that form fails. The planner text, the Agent tools note and the docs now show `git ls-files '*.css' | xargs -n1 csstree-validator`, which also skips `node_modules`. Found by installing the tool on a Pi and running it against a real project.
- **A missing managed tool always shows how to install it.** Gitleaks and the CSS syntax check now appear in the System tools list under Updates & installs when absent, with an Install from Agent tools link on both Mac and Linux (the link was limited to `gh` and `node`, and hidden on a Mac). Homebrew's Install (All) still leaves them out because Agent tools installs them. Help search finds both.
- **A read-only Claude story that only wrote a plan is no longer shown as a success.** Claude's plan mode cannot run commands or start a server, so a verification story assigned to it used to exit 0 with a plan and no checks run. The run is now recognised as incomplete, with a reason that says to plan the step as a human or CI story, or, if it only needs the project's tests and syntax checks, switch the story to workspace execution and retry. Edit-mode Claude stories may now run the managed read-only scanners (`gitleaks git`, `gitleaks dir`, `csstree-validator`) that the planner tells stories to call.

## [0.6.61] - 2026-10-23

### Added

- **Verification tools install from Agent tools.** Gitleaks (the secret scan the standards ask for before a commit) and a CSS syntax check (csstree-validator, locked with install scripts off) are pinned in the catalog beside Claude Code, Codex and the rest, and are on every agent's PATH once installed. They need no sign-in, so their cards show none. Optional tools in Host readiness now lists both with a link to install them.

### Changed

- **A task's rendered result sits in a bordered box that scrolls.** The Markdown is still rendered (headings, lists, code), but a long result no longer stretches the task detail; the box is labelled and keyboard-focusable.
- **A task's definition of done renders as Markdown in the same bordered, scrolling box**, labelled and keyboard-focusable, and both boxes fit a phone screen without the page scrolling sideways.
- **The run log hides terminal colour codes and progress redraws** so a tool's output reads cleanly. The stored log is unchanged.
- **Put installed tools on my PATH now includes the managed Node.js**, so node and npm work by name in a new terminal on a host where the Agent tools installed Node. An older PATH block that lists only the tools folder is offered the fix again.
- **The delegator pack tells the planner what a read-only agent cannot do.** Installs, builds, `npm audit` and preview servers go to a human or CI with exact commands, and the verification tools are named instead of asking a story to install a parser.
- The starter standards name the secret-scan command (`gitleaks git --staged --redact`), so a story can run it instead of reporting that it had no scanner.

## [0.6.60] - 2026-10-23

### Fixed

- **Task results render structured agent handoffs.** Markdown headings, lists, inline code and fenced command output now render in task details with the same safe link and image policy used for Ops reports.

- **Discord issue intake uses the correct Hermes action.** Coordinator guidance now directs Hermes to call `mcd_project` with `issue_task`, so a linked GitHub issue can create one review-gated, idempotent work card without asking the operator to paste its body or provide a board-card number.


## [0.6.59] - 2026-10-23

### Fixed

- **Updates can apply the issue-task schema.** The GitHub issue-task migration now follows the existing `0020` schema migration, so source-checkout updates start cleanly instead of rolling back.


## [0.6.58] - 2026-10-23

### Fixed

- **Discord can now create reviewed issue tasks.** The bundled Hermes plugin exposes the opted-in `issue_task` action, restricts it to Codex, Claude Code, or OpenClaw, and has an explicit safe `--upgrade` installer path for an already installed plugin.


## [0.6.57] - 2026-10-23

### Added

- **Hermes can turn a linked GitHub issue into a tracked task.** Chat now has a “Give Hermes an issue” action, and paired Discord has an opt-in Issue tasks capability. The configured GitHub connection reads private issues without public page extraction, creates one idempotent Hermes-assigned task, and keeps normal route approval, run history, handoff, retry and review controls.

## [0.6.56] - 2026-10-23

### Fixed

- **Task titles remain readable on phones.** The mobile task row now keeps the title in its text column after the Task ID label is shown.


## [0.6.55] - 2026-10-23

### Fixed

- **Reviewed project maps can now be revised before dispatch.** Replanning no longer requires an impossible dispatch pause when no story has started. The prior reviewed map remains recoverable until its replacement is submitted.
- **Replacement-plan recovery remains available through map review.** “Keep current plan” restores the original reviewed or paused revision without losing the prior map.


## [0.6.54] - 2026-10-23

### Changed

- **Task identifiers are now visible wherever tasks are reviewed.** Every task-list row and task-detail heading displays its `Task #`, including Hermes planning tasks.

## [0.6.53] - 2026-10-23

### Added

- **Paused projects can now replan remaining work safely.** The operator records what changed, Hermes returns a new continuation revision for unstarted work, and the original plan stays available until the replacement is approved. Completed and attempted cards, run history, accepted handoffs and shared memory remain intact.

### Changed

- **Superseded work is explicit and non-destructive.** On approval of a replacement revision, untouched old cards remain visible as `Superseded by replan` backlog records and cannot dispatch. A duplicate replan request reuses its existing planning pipeline.


## [0.6.52] - 2026-10-22

### Changed

- **Preview verification is now planned as a one-command, evidence-producing checkpoint.** Visual and container work requires a repository verifier that starts only its own loopback preview, waits for health, checks the planned URLs, captures screenshots when the declared runner supports them, records the checked commit and results, then stops its own PID on success, failure or cancellation before human review.

## [0.6.51] - 2026-10-22

### Changed

- **Bamcio LLC is now the fixed product footer owner.** The standard footer identifies the product and Bamcio LLC, then reports version, environment and API/web commit identifiers. The signed-out screen uses the same ownership.

### Fixed

- **Repository-backed plans now require verified delivery.** Coordinator guidance requires a final branch-publish story after checks, confirmation that the remote has the exact commit, an optional pull request when requested, and a recorded pipeline result. A local commit or an empty setup branch no longer counts as delivery evidence.


## [0.6.50] - 2026-10-22

### Fixed

- **Managed agent tools now survive Codex login-shell startup.** Agent runs restore their scrubbed dashboard tool path after `bash -lc` loads a user profile, so installed Node is available to `node --test` and other task commands.
- **Story reruns are available from task details.** A successful agent story awaiting handoff now offers the same rerun action as the Project view.

## [0.6.49] - 2026-10-21

### Fixed

- **Dashboard-created repository clones now retain their branch-scoped agent Git grant.** Codex can commit recovered work on the setup branch instead of receiving a read-only Git directory.
- **Dispatched agent runs now receive the dashboard-managed Node runtime on PATH.** Static Node tests run when Node is installed through Agent tools.
- **Paused projects again expose “Rerun same story” for completed but unaccepted agent handoffs.** The retry keeps the approved scope, workspace, and run history.

## [0.6.48] - 2026-10-21

### Fixed

- **Project plans now establish execution readiness before dispatch.** The Coordinator receives the host's Node, Docker-engine and GitHub CLI state, separates sandbox-safe file work from human runtime verification, and blocks plans that assign Docker, browser, signing or similarly privileged checks to an agent.
- **Repository-backed projects now run from the dashboard-created clone.** The setup branch and Git metadata are retained for every story instead of continuing from the draft's scratch folder.

## [0.6.47] - 2026-10-21

- **Switch queued project tasks between memberships:** choose Claude or Codex on pending tasks without waiting for a failed run. The operator-approved amendment retains scope, mode, dependencies, history and project pause state; a task that starts before approval is rejected.

### Fixed

- **An update that is blocked now says why, next to the Update button.** It lists the work it is waiting for, such as a project in progress, a queued task or a run waiting for a decision. It says that a project can be paused with Pause dispatch and resumed after the update, and links to Projects and Tasks. It used to show only a disabled button.
- **Release tooling:** `publish-release.sh --package` waits up to two minutes for the tag to start the release workflow, and starts the workflow for that tag itself if GitHub did not. This happened on the MCD repository for 0.6.45 and 0.6.46. A late duplicate run skips, because the release already exists. Release script tests now run in both repositories.

## [0.6.46] - 2026-10-21

### Added

- **Amend the brief of a project in progress.** Under Project brief & planner, *Amend brief* adds dated corrections, such as originality rules or answered questions, without restarting the project. The approved plan and its scope stay as they are. Stories that start afterwards receive the newest amendments first (bounded to 3,000 characters), and the full brief file holds every one. Each amendment is recorded in the project memory.
- **A loading card while a project opens.** It says which project is opening and what is loading, shows a quiet skeleton of the page and, after a few seconds, notes that it is still working. The project in the list shows "Opening…" with a small spinner. Motion stops when the visitor prefers reduced motion.

### Fixed

- **Opening a project could pause for seconds.** Since 0.6.42 a page waited for `openclaw agents list` whenever its one-minute cache had expired, which is slow on a Pi. Pages now get the last known agent list at once and refresh it in the background. Only submitting a plan waits for a current list.

## [0.6.45] - 2026-10-20

### Added

- **The dashboard sets up the project's repository as step 1.** Tick **Create a private GitHub repository** in the project brief panel. On submission, after every other check passes, the dashboard does the following with this host's `gh` sign-in and no model:
  - creates the private repository, commits README and .gitignore on `main`, and clones it into the project folder;
  - creates and pushes the `project-<id>/setup` branch;
  - adds the repository to the GitHub list and grants agents that branch.

  The review shows it as Step 1, and Hermes plans the work inside the clone instead of planning repository creation. A failure leaves the plan unchanged, and a retry skips the steps already done. Coordinator guidance version 16.
- **Reference art in the Media studio.** Drop images, or choose them, under Reference art: PNG, JPEG, WebP or GIF, up to 10 MB each and 24 per project.
  - They are saved in the project's `media/references/`, shown as thumbnails and can be removed.
  - The planner and every story are told where they are and to follow them for style. A media slot can list one in its `refs` so generated images match it.
  - The bytes must be a real image. Uploads are recorded in the project memory.
  - The Media studio tab now shows for every project, even before it has media slots.
- **Space use.** The Media studio shows how much the project's media uses (reference art and generated takes) and how much space is left on the disk, with a warning above 90% full. Housekeeping shows total project media, the disk, and the five largest projects with a link to each Media studio.

### Fixed

- **Fix automatically could leave a story it had just made high-risk on a free route.** For example, `deploy-verify` was raised to high with no fallback that is not free. Such a story now moves to the cheapest subscription route this host allows, and the list of changes says so. With no subscription configured, it stays listed for an edit on the map.
- **A long brief no longer hides its later sections from stories.** Each story still carries a bounded part of the brief (6,000 characters, so prompts stay small). The cut-off now names a private file with the full brief, beside the project ledger, so an agent can read the rest, such as art direction, when it needs it. It used to point at the Projects page, which agents cannot open.
- **A high-risk story left on "Agent default" is no longer given a free main model,** which the standards check would refuse.

## [0.6.44] - 2026-10-20

### Added

- **Use one route for all stories.** Before submitting, pick the model every agent story runs on (subscription routes are listed first, for example Claude Haiku) and up to five backups in order, instead of changing each story by hand. It is saved as a new revision; human stories are not changed. Choosing no backups keeps each story's own. A free route is never put on a high-risk story.
- **Stories no longer need a per-task model choice to run.** A Hermes or OpenClaw story with no model ("Agent default"), or one the gate cannot price, is given a reviewed free model and the agent's other reviewed free models as fallbacks. This applies to new plans, saves and validation projects; high-risk stories get no free fallbacks. A rate-limited or out-of-quota free endpoint hands the story to the next route by itself.
- **Fix automatically in the standards check.** When a submission is blocked, one button saves a new revision with the safe fixes; anything left is still listed for an edit on the map. The fixes:
  - each story's risk is raised to its area's minimum;
  - high-risk stories lose their free fallback routes;
  - a high-risk story on a free main route moves to its first approved fallback that is not free.

### Changed

- **A failover between two OpenClaw models keeps the story's agent.** It used to drop the target, so the run went to `mm-main`, which does not exist on a fresh install.
- **The planner is told the rules the check enforces:** Hermes coordinates and is not assigned implement, test or edit stories; each story's risk is at least its area's minimum; a high-risk story never uses a free route, as its main route or as a fallback. Coordinator guidance version 15.
- **The standards check lists each problem once.** It used to repeat a story when a fallback route broke the same rule.

## [0.6.43] - 2026-10-20

### Fixed

- **Validation stories failed with `PRICE_UNKNOWN: an explicit priced model is required`.** They left the model blank, and every run needs an explicit one. Each validation story now names its model when it is created. OpenClaw uses the agent's own model, or OpenClaw's default. Claude Code and Codex use their cheapest subscription models; Grok Build uses its default. A project created by 0.6.42 or earlier keeps its blank models: close it and press Start validation project again.

## [0.6.42] - 2026-10-20

### Fixed

- **A project could not be submitted to an OpenClaw agent that OpenClaw lists but its config file does not.** The validation project's `-oc-developer` story was refused as "OpenClaw target is no longer configured".
  - OpenClaw targets now also come from `openclaw agents list --json`, cached for a minute and refreshed right after Coordinator setup. This covers project submission, route choices, the task panel and route recovery alike.
  - CLI output is parsed past log lines such as `[plugins] ready` that can come before the JSON.
- **MCD's Coordinator setup could not run OpenClaw.** It built the agent environment from an RCD-only module. Both products now use their own dispatcher's environment, and a test runs the real command runner.

## [0.6.41] - 2026-10-20

### Changed

- **Fixed: Coordinator setup kept offering to create OpenClaw agents that already existed.** It read only OpenClaw's config file, which on some installs does not list agents that `openclaw agents list` reports. That kept Start validation project locked. Setup now asks OpenClaw itself, the same source as the Agents page, and an agent that already exists counts as done rather than as a failure.
- **Coordinator setup shows its work.** Apply setup now runs on the host in the background, while the panel shows an "Applying setup" card:
  - a progress bar and "N of M done";
  - each item as waiting, working, done or failed;
  - the setup log, with every file written and each `openclaw agents add` command and its output.

  It cannot run twice: the button and the other setup actions are disabled while it works, the server refuses a second apply, and a reloaded page picks the running job up again. The log is kept with the last setup record. The panel also says that setup itself creates no tasks; the validation project does.

## [0.6.40] - 2026-10-20

### Changed

- **Coordinator setup is done by the dashboard, not by a Hermes project.**
  - Pick *Stable start* or *I'll configure the platforms myself*, then pick the platforms.
  - Each platform is checked without a model: installed, starts, and has a usable route. Anything not ready shows its fix.
  - Stable start previews and then creates only what is missing: OpenClaw role agents from versioned templates (`packs/agents`, registered with `openclaw agents add` on OpenClaw's default model), shared-memory notes and project folders.
  - Existing agents and files are never changed; a stale preview is refused; applying twice creates nothing.
  - **Start validation project** then creates one read-only story per ready platform plus your review, replacing the 15-story Hermes bootstrap plan that could fail mid-way.
  - New help guide *Set up the agent platforms*; Hermes Coordinator guidance version 14.

## [0.6.39] - 2026-10-20

### Added

- **One-click packaged updates, as on RCD**: on a packaged install with release-signature trust, **Check for updates** then **Update to X.Y.Z** is one confirmation. The server downloads the release, verifies its signature against the key pinned on this Mac, stages it and installs it with the usual drain check, data snapshot, health check and automatic rollback. A page reload or leaving the page during staging carries on with the update you confirmed. Without signature trust the pasted manifest SHA-256 and the separate install confirmation stay as before, and the panel says how to switch.
- The packaged Updates panel shows each step of an update (download, verify, prepare, safety checks, backup, switch, restart and health check, finish), how it ended and a log, recorded by the helper in `<root>/state/operation.json`. It survives the service restart and reports a helper that stopped without a result.
- `update_helper.py enable-signed-updates --fingerprint SHA256:... --allowed-signers FILE` switches an existing install to signature trust after you name the key, and `update_helper.py refresh-helper` brings an older pinned helper up to the current version. The update path changed: run `refresh-helper` once after installing this release so the helper writes the step record and knows `enable-signed-updates`.
- **Live status, same as RCD**: Tasks, Projects and the task panel now refresh within a moment of a card, run or project changing, over a small `GET /api/events/stream` feed, and poll less often (every 15 seconds) while it is connected. Polling stays the fallback when the stream is down or busy. The feed carries only ids and short state names, never run text, and its memory is fixed (one shared ring of 256 events, at most 16 open streams). Changes made by another process still show at the next poll.

### Changed

- **Same as RCD, from the congruency pass**: a missing agent CLI on the MCP page is a quiet "Not available on this host" note instead of an error, and a failing list command still shows its own redacted message. Optional system tools refresh their rows after a health check and show a newer version only beside an outdated tool. The task editor gains Maximum attempts and Retry backoff, so a failing task can retry by itself. The project review's Spending and billing note says failed planning steps move to the next approved route and the project stays open to revise and retry. Smaller alignments: Service actions width, Housekeeping spacing, the Profile readiness link to Agent roles. Overview explains a stopped or missing macmon in a plain sentence instead of `macmon disabled`.
- **One help text for dashboard updates**: the update guide now describes Check for updates, the single Update button (signed or source-checkout installs) and the pasted-digest fallback the same way in both apps. The optional system tools guide says what Check for updates shows.
- **MCD's source-checkout update looks and works like RCD's updater**: a Running release card (version `installed → latest`, Check for updates, progress bar), an Update available card with the release notes and one Update button, the same confirmation card, and the shared step-by-step progress view with its log. The update itself is unchanged (signed tag, backup, automatic rollback). The progress view gained an option to name an updater's own steps; RCD carries the same component.

## [0.6.38] - 2026-10-20

- Preserve usage-only accounting when deleting tasks, chats, or projects; distinguish configured agents from native session history and recognize the free router price.

### Added

- **Model recovery settings:** choose ordered configured fallback routes, optionally include free/membership alternatives in future story maps, and explicitly allow configured memberships or separately approved paid API routes on a free-only installation. The paid toggle never authorizes a run by itself.
- **Local reliability advice:** repeated provider, timeout or invalid-output failures show possible costs and link directly to the recovery toggle. Healthier alternatives take priority without enabling paid routes automatically.
- **Shared-feature parity checks** and a source inventory covering planning contracts, bootstrap, recovery settings and task controls.

### Fixed

- **Bootstrap starts from a built-in editable plan.** Review and submit bounded readiness, configuration, verification and human-action stories without needing a provider to generate valid plan data. Starting setup again reopens its existing project.
- **Planning recovery keeps the same task:** one bounded output repair supplies validation feedback, then approved alternatives are tried. Project retry resumes its failed step; normalized free-route aliases cannot cause repeated automatic attempts.
- **Approved dispatch survives provider errors:** the app derives the approved dependency order itself if dispatch advice fails. Scope, route approval and human acceptance gates still apply.
- **Task controls match across dashboards:** failed stories offer the same free, membership and paid retry choices; timeouts retain their partial-work review requirement. Recovery alternatives must satisfy story risk rules.

## [0.6.37] - 2026-10-20

### Fixed

- **Planning retries reuse their task card.** Manual retries and automatic approved-route fallbacks keep run history together instead of creating another failed planning card each time.

## [0.6.36] - 2026-10-20

### Fixed

- **Failed project-planning tasks can be retried directly.** Retry the current failed planning step on its existing or another already-approved route without restarting completed planning steps. Project-owned tasks no longer show a generic board Run action that cannot retry their approved scope.

## [0.6.35] - 2026-10-19

### Fixed

- **Bootstrap planning now requires bounded stories:** the bundled setup brief asks for explicit instructions, scope and acceptance criteria, with read-only readiness checks separated from configuration work.
- **Malformed planning output can recover:** when a planning run succeeds at the process level but returns data that fails project validation, MCD retries the same planning step on the next already-approved route. The retry never starts project stories; invalid saved output is no longer offered as resumable.

## [0.6.33] - 2026-10-19

### Fixed

- **Project planning recovery** retries coordinator, planner and plan-review failures, timeouts and interruptions on the next approved route, including reviewed-free Hermes routes when free-only dispatch is enabled. Exhausted planning routes leave the project editable and retryable; recovery never starts project stories.

## [0.6.32] - 2026-10-19

### Fixed

- **Coordinator setup readiness** now tells the operator to apply Hermes guidance when it is missing and links directly to Agent roles.

## [0.6.31] - 2026-10-19

### Added

- **Coordinator setup kickoff:** Profile checks that Hermes is installed, assigned as Coordinator, guided and has a default model. When ready, it creates and opens a reviewable agent-platform setup project draft from the saved preferences; it does not start model work or alter platform configuration.

### Changed

- **Agent setup guidance:** Hermes is shown as the fixed Coordinator, while worker, reviewer and security labels remain configurable for other installed platforms.
- **Packaged Hermes guidance** now explains the in-app setup-draft flow, platform readiness checks, preservation of existing agent files, and human-only setup steps.
- **Optional tool versions:** Check latest versions shows the current Homebrew version beside each installed component and uses the verified Agent tools catalog for managed tools.

### Fixed

- **MCP diagnostics:** Failed server-list checks now show a short, redacted CLI error instead of only the exit code.

## [0.6.30] - 2026-10-19

### Changed

- **Project and media actions:** human-assigned stories link to task details, their project Media studio, and approval guidance. The media flow keeps slot costs, estimates, and the explicit generation and review gates visible.
- **Clearer navigation:** project planning and approval dialogs link to in-app how-tos; missing fal credentials link to Settings; media prices link back to Projects; the setup prompt appears on Overview only.
- **Simpler operational pages:** Services, Agents, telemetry, Help, and Settings use shorter summaries and expandable technical details.

## [0.6.29] - 2026-10-19

### Fixed

- **A freshly installed managed Hermes could not start** under your own Hermes home: Hermes 0.22.0 keeps each install's dependency environment under the home that installed it, so the command wrapper (which runs with your `~/.hermes`) found none and stopped with "no dependency environment is committed". The wrapper now links that one per-install folder into the home in use (a profile maps to its root; an existing folder is never replaced).
- **Health check** shows the tool's own error line when it cannot run, and no longer calls a working managed copy "needs attention" because an older copy (for example Homebrew's `gh`) comes first on your PATH: that is a tip, with the `brew upgrade` suggestion.

### Added

- **Repair** on an Agent tools card whose command wrapper is out of date (installs made by an earlier release): rewrites the wrapper for the installed version. Nothing is downloaded and the version does not change.
- **See what was already made, and manage what it costs to keep.** The Media studio now shows every published slot as a gallery (the picture, or the clip with its player) with its size, and tucks Regenerate under *More* once something is done. A **Storage** line says what the published media and the unused takes take up, and **Clear unused takes…** deletes the generated takes of slots you have already decided (published or skipped), after a confirmation. Takes still waiting for your decision and all published files are never touched. New operator-only routes: `GET /api/media/published` (one published file of a slot named in `media/slots.json`) and `POST /api/media/clear-unused`; `/api/media/slots` now returns `storage` and each slot's `published_bytes`.


## [0.6.28] - 2026-10-19

### Fixed

- **Upgrading a tool you installed yourself (Hermes, `gh` from Homebrew) was always refused** with "The native version could not be verified". The tools helper put the macOS sandbox up before it re-read the tool's version, and the sandbox hides the home folder, so Hermes (in `~/.hermes`) could not run and every Upgrade was refused with nothing shown. The version is now read first and the plan reuses it. A test reproduces the sandbox.

### Changed

- **Settings is reorganised into three tabs**: *Settings* (preferences, Hermes on Discord, private credentials), *Updates & installs* (dashboard, agent tools, optional system tools) and *Maintenance & access* (housekeeping, report storage, bug reports, roles, GitHub). Old links such as `/profile#agent-tools` or `#github-settings` open the right tab. Explanations moved out to How-to links, hover text and the docs; controls are switches, a segmented appearance control and one compact row per credential instead of paragraphs and checkboxes.
- **One card for every installable thing**, the same one the setup checklist uses: a status mark, the version (`installed → latest`), one line of state, the buttons, a progress bar while it works, the log, and a **health check** with next steps. The dashboard update, each agent tool and each optional system tool use it.
- **Private credentials** are one list of cards (signed-in agent, OpenRouter, fal.ai, Discord bot, GitHub) merging the old key guide and the input fields: saved or not, one line on what it is for, a Get a key link, and Save, Remove, share and spending controls on the same card.
- **Tasks lanes are cards**: each status (In progress, Needs approval, Queued, Backlog, Failed, Done) is its own bordered card with a coloured edge, the status pill, a count badge and a one-line description, so the lanes are easy to tell apart. An empty lane drops its column header.
- **Every menu page opens the same way**: icon and title, one line saying what the page is, a **How-to** link into the documentation, and the page's actions on the right. Long explanations that did not need to be on screen (Agent access, billing and rate notes, model facts, ops trend, media, GitHub) are folded behind a quiet **Notes** line; the safety warnings in confirmation dialogs are unchanged. Projects trims its explanatory text and shows the four-step workflow as tiles. New How-to: *Read jobs and telemetry*.
- **Media: the studio and the price list are separate, and human media stories link to the studio with the cost up front.** The project's *Media* tab is now the **Media studio** (spent so far, left to make at the chosen tiers, waiting for review, and the spending acknowledgement in a bordered box). Agents → *Media* became **Media prices**, a price list; generating for a folder that is not a project moved into a folded section there. A human story about media (in the task row, the decision box and the card panel) shows a callout: published slots, about what is left to spend, what has been spent, and **Open media studio**. `GET /api/media/project/{id}` and `/api/media/slots` now return `cost` (estimates from the ledger and the slots' prices; fal's invoice is the truth).
- **Screen audit pass over every page in MCD and RCD**: Settings' Maintenance & access panels (Housekeeping, Bug reports, Agent roles, GitHub actions) get the same header as the rest, with a status pill and How-to link, and environment-variable instructions folded behind a Notes line; Services shows seven columns that fit (PID sits with the state, run counts share one column); Help and the Pi health page use the shared page header; Ops reports drops a duplicate list of report folders and folds its fleet-health notes; the by-hand update steps are folded; Projects loses a stray hint and punctuates the media banner. New How-to: *Keep the dashboard tidy*.

### Added

- **Agent tool health check** (`GET /api/agent-installs/health`): runs each installed tool's version command, says whether a new terminal reaches the managed copy, and lists next steps (upgrade, sign in, fix the PATH). It runs by itself after every install or upgrade.
- **Optional system tools in Settings**: **Install (All)** and **Upgrade (All)** for Python, ffmpeg, Docker (with Colima) and `gh` through Homebrew, as one job with a progress bar and log, the Homebrew prerequisite and its install command shown first, **Check for updates** (what Homebrew reports outdated), **Start Colima**, and a health check (`/api/host/readiness/tools`, `/tools/health`). On Linux it shows one `apt` command to copy and never runs it.
- Two How-to guides, *Install or upgrade the agent tools* and *Install or upgrade the optional system tools*.

## [0.6.27] - 2026-10-18

### Fixed

- The host readiness network check no longer reports OpenRouter as unreachable: Python's default client was refused with a 403 by OpenRouter, which is an answer from a reachable server. Any HTTP answer now counts as reachable, the check sends a normal User-Agent, and a real failure names its reason.

### Added

- **GitHub CLI (`gh`) in Agent tools**: a pinned, checksum-verified per-user install (no administrator rights) for Linux arm64 (tar.gz) and Apple Silicon (zip, with a new safe zip extractor that refuses links, devices and anything outside the folder). Its sign-in note warns that a signed-in `gh` stores a credential any full-shell agent can read; pushing a branch needs only the SSH key from Host readiness.
- **Website property** plans must leave a preview script (`tools/preview.sh`) that serves the site on the host's Tailscale address, a `/health.txt`, the clickable address of every page, a curl check and the stop command, so the human look sign-off has something to open and test.
- **Per-slot media resolution**: a slot in `media/slots.json` can set `resolution` (`1K`/`2K`/`4K` for pictures, `480P`/`768P`/`1080P` for MiniMax clips) so a small picture or a retro clip is not made and billed at the tier's full size; the request and the estimate both follow it. The Website property type now tells the planner how to keep the media bill small.
- **Host readiness installs and updates tools**: each missing optional tool says how to get it (Agent tools for `gh` and Node; a copy-paste administrator command on Linux). On a Mac with Homebrew the wizard installs ffmpeg, python, docker and colima, starts Colima, and **Update tools with Homebrew** runs `brew update` and upgrades only its own packages, as a one-at-a-time job with a live log, a clean environment and a time limit. It checks Homebrew and Colima first and, without Homebrew, shows its official install command for you to run.

## [0.6.26] - 2026-10-18

### Fixed

- The Setup wizard's host step is tidier: the workspace controls are grouped with a compact Save button, and the host readiness panel is rebuilt as an even list of cards with status badges, aligned actions, a two-column git identity form, and a public-key block that wraps cleanly on a phone.
- Host readiness on a Pi: **Test GitHub access** no longer fails with "Bad owner or permissions" on the system ssh config (the test now ignores system and user ssh config); "ready to deliver" now needs a key GitHub has actually accepted, not just a key that exists; Claude Code installed after startup is recognized as an agent that builds; and tools the dashboard installed are found in RCD's own tools folder, so the PATH row and Node detection no longer say nothing is installed.

## [0.6.25] - 2026-10-18

### Added

- A fix for tools the dashboard installed that a plain shell cannot find (typing `codex login --device-auth` on a Pi said *command not found*): the sign-in command shown on each installed tool now starts with its full path when its folder is not on the PATH, and Host readiness can put the installed tools on the PATH for new shells (**Put installed tools on my PATH**, idempotent, a marked block in `~/.profile` and `~/.bashrc`).
- **Host readiness** in Setup wizard step 1: a checklist of what the machine needs to build and deliver projects (workspace folder, git, git identity, GitHub access, an agent that can write code, optional tools, disk, and an on-request network test) with one-click fixes that each do one named thing: create the workspace folder, set the git identity, make a GitHub SSH key (the private half stays on the host) and test it. Hermes is shown as a manager, not a builder. Built so a new Raspberry Pi can be made ready without hand configuration.

## [0.6.24] - 2026-10-18

### Fixed

- The media panel's Generate buttons no longer sit dimmed and silent until the spending box is ticked: pressing one without it says what is missing and takes you to the box.
- Generation progress now sits under the slot's own button: a spinner and a status line (waiting, generating with fal's progress text, finished, or the failure), and the button reads Generating… and stays off until it finishes. The list at the bottom of the panel is gone.
- **Accept anyway** is now on the board's task panel too, beside Rerun, for a failed project story whose agent finished and reported unfinished work. It was only on the Projects page before.

### Added

- **Other** project type for work that does not exactly fit Web app, Packaged app or Website property: the plan says which type it resembles and which of that type's gates it keeps or drops.
- Every project type now asks for documentation that shows the application: a README with a hero screenshot, a Mermaid architecture and data-flow diagram when the project is more than a local install, and a screenshot and how-to for each application area beyond installation and sign-in. Screenshots come from a Playwright script in the repository run by a person or the pipeline (agents cannot run a browser); the plan gets warnings if there is no README story or no such story. The browser-check warning no longer fires for an agent that only writes the screenshot script.
- The project consultant asks for the project type before it starts (a required dropdown with Other), tells the consultant the type's planning guidance, says in the brief which type it is, and hands the type to the plan when you review the brief.
- Every project type now asks that the project ends in the remote repository: the working folder is a clone of the repository (not a scratch folder), and the plan has a delivery story (push the project branch, open the pull request) and one that reads the pipeline result. A plan without one gets a warning. The repository is public for an externally packaged MIT-licensed app and private for a proprietary one, and the plan says which. The first website project finished with nothing pushed because it ran in a scratch folder.
- Help, the help chat and the docs now cover project types (picking one, plan checks, the website guides), making media with fal (tiers, progress, Another take, accepting and publishing), media spend (estimates are an upper bound, repeats and unpriced runs are shown), creating or replacing the fal key (fal fixes its model list at creation), and Accept anyway. Five new how-tos; the project consultant chat is told the project types and the media rules.

## [0.6.23] - 2026-10-18

### Fixed

- Media spend was under-reported: Veo clips had no price, so only images were counted (about $2 against $16.88 on fal's own usage table). Every model now has a price checked against fal's billing, 2K pictures are priced at 1.5 units, and a run with no price is shown as unpriced instead of zero.
- Double generation: a slot with generations still waiting for review is no longer generated again unless you choose Another take, the panel confirms each request with its estimated cost, and the spend line shows how many runs were repeats.

### Added

- MiniMax H3 Max and H3 Max Turbo clip models (text to video, image to video, and start-and-end-still transitions), about a fifth to a half of Veo's cost. They are the standard and draft video tiers; Veo 3.1 is the premium tier. fal fixes a key's allowed models when it is created, so a key made earlier needs replacing: the key guide now lists the exact endpoint ids to add, and says so.
- Project types can set the media tier the panel starts on. A website's background clips start on the cheapest video tier.
- A website design guide ("Making a stylized website that needs little adjustment") that the website property type hands to its planner and agents: one visual language (the approved hero still is the style reference for every other picture), 16:9 photographic cards, wide establishing clips with the ambient loop as a texture, layout rules that broke on a real site, and a responsive review at eight widths in both themes. The type gained matching failure points, planner text and a plan check for the responsive review. A companion guide records the starting spacing, sizing and timing values (1.5 second theme crossing, header and card sizes, breakpoints) for the design direction story to carry into DESIGN.md as tokens, plus the collapsible phone menu and em media-query rules.

## [0.6.22] - 2026-10-18

### Added

- **Accept anyway** on a failed story whose agent finished and reported unfinished work. You give a reason (at least ten characters); the agent's own report and your reason are recorded as the handoff (marked as accepted despite the report, with its gaps still listed), the decision goes in the project ledger, the run stays failed in the history, and dependent stories are released. A story that crashed or timed out has no report to accept and still needs a retry. `POST /api/projects/{id}/stories/{card}/accept-despite-report`. It exists because some checks cannot run where an agent works (a browser, a loopback server), so an honest "unfinished" would otherwise block the project for good.
- All three project types now flag an agent story that asks for rendering, a browser console check or screenshots, and tell the planner to keep agent verification static and leave rendering to the human preview.

## [0.6.21] - 2026-10-18

### Added

- **Media review is part of the project.** A project whose working folder has media slots gets a **Media** tab, and a banner on the project page while slots still need a decision. A human story about media (and the board card for it) shows **Open media review** with where the slots stand, and its decision box shows a summary you can use as your decision. The same panel still opens from Agents, Media. `GET /api/media/project/{id}`.
- **Persistent, systematic decisions.** Each slot ends published or skipped. **Accept and publish** (one click), **None of these: make another**, **Skip: use the fallback** and **Restore** are all recorded in `media/decisions.json` in the project folder (what was generated, accepted, rejected, published or skipped, and by whom), and mirrored into the project's ledger so the project remembers them. The panel groups slots as waiting for your decision, not made yet, skipped and published, and says when every slot is decided. `POST /api/media/decision`.
- **Generations survive a restart.** Every submission to fal is journaled; a generation that was in flight when MCD restarted is finished at the next start (its result is fetched and saved as a candidate) or marked failed in the ledger, and is never resubmitted.
- **No accidental repeats.** MCD refuses to regenerate a slot that is published unless you choose Regenerate, and refuses a second generation for a slot while one is running. Results appear as each job finishes, not when the whole batch does.

### Changed

- The media panel is a review flow: published slots are collapsed with a ✓, candidates show as thumbnails or players with an Accept button, and Generate only appears for slots not yet made (or after you choose Regenerate or Make another).

## [0.6.20] - 2026-10-18

### Added

- **Publish in the media panel.** After **Use this one**, a **Publish** button validates and converts the picked file (a resized JPEG for a still; silent WebM and MP4 with a seamless loop blend and a poster for a clip), then records its tool, model, prompt and date in `media/provenance.json` and `assets/ART-INVENTORY.md`, with MCD's own code (nothing from the project folder is run). No terminal step is needed any more; the project's `tools/media/media.py ingest` still does the same thing. `POST /api/media/publish`. A draft too small for its slot is refused with the reason.

### Fixed

- Feedback now appears beside the button you pressed. **Use this one** worked but confirmed at the very bottom of a long panel, so it looked like nothing happened. The chosen candidate is marked, the inbox file is shown with a Publish button, and errors and results show under that slot.

## [0.6.19] - 2026-10-18

### Added

- **Candidates are shown in the media panel**: each generated image is a thumbnail that opens full size, and each clip is a small video player, so a visual choice can be made where the **Use this one** button is. Served by an operator-only viewer (`GET /api/media/candidate`) that returns only real `<slot>-<number>` media files in the project's `media/candidates` folder.

### Fixed

- A slot no longer claims another slot's candidates. `hero-light` (a video slot) was listing the candidates of `hero-light-still`, and **Use this one** could copy a still into the video slot. A candidate now has to be exactly `<slot>-<number>.<media extension>`, a regular file directly in `media/candidates` (links are refused), for listing, viewing and picking.

## [0.6.18] - 2026-10-17

### Fixed

- Generated stills are now made in the shape of their own slot. The media panel asked every image for a wide 21:9 frame, so the square property-card illustrations and the 16:9 About vignettes came out the wrong shape. The aspect ratio is now the supported one closest to the slot's width and height (a 1200 by 1200 card is 1:1, a 1600 by 900 vignette 16:9, a 2560 by 1100 hero 21:9), and an explicit choice still wins.

## [0.6.17] - 2026-10-17

### Fixed

- A branch grant no longer reaches a story where its clone does not exist. A project in a plain scratch folder that still had a grant was told "a story is finished only when its work is committed on the branch", so a story that did all its work reported itself unfinished and failed. A grant now applies only to clones that are real git working copies under the story's working directory; with none, the story gets no git context and the normal no-push rule.
- Claude stories can run the usual project checks without approval in an unattended run: `python3 -m unittest`, `python3 -m py_compile`, `python3 -m json.tool`, `python3 tests/...` and `xmllint`, in addition to the isolated forms that were already allowed. Plans and projects naturally write the plain forms, which previously needed an approval nobody could give. This is not a general shell.

### Added

- A **Media** button on the Agents page opens Billing & rates straight to the Media models section, expanded, so the fal models, prices and Generate panel are one click away. Billing & rates still opens with that section collapsed.
- **Generate all missing** in the media panel: one tier, one price total (models with no listed price are called out) and one confirmation, then one request per slot that still has nothing published, no candidate and no approved still to wait for. Clips whose stills are not published yet are counted as waiting, so run the stills, pick and ingest, then run it again for the rest.

## [0.6.16] - 2026-10-17

### Added

- **Project types**: choose Web app, Packaged app or Website property when you create a project (MCD suggests one when the brief clearly fits). The planner is told the type's how-to and known failure points, and the plan review shows **Plan checks** for the type: whether there is a file verification story, a preview checkpoint before a human approves how something looks, the human sign-offs, and whether a story needs a container engine or generated media that an agent cannot supply. Warnings only; nothing blocks. Types are data files you can extend. `GET /api/project-types`, `POST /api/project-types/suggest`, `GET /api/projects/{id}/checks`. See `docs/configuration/project-types.md`.

### Changed

- **Delete project** now works only on a closed or completed project, so Close (and its cleanup) always comes first. A draft, review or failed project must be closed before it is deleted.

## [0.6.15] - 2026-10-17

### Fixed

- A good plan is no longer thrown away over small slips from a free planner model. Before validating a planner's answer MCD now drops a route with an empty model (and clears routes on human stories, which are not run), drops blank `touches` entries and maps near-miss work kinds such as `tests` to `test`. Unknown work kinds and real path problems are still refused. A plan that already failed this way can be recovered with **Resume saved plan**, without running the planner again.

### Changed

- **Close project** now offers to delete the project in the same step: after the reason, one confirmation deletes the project with its tasks, ledger and saved records (the working folder is kept). Cancelling keeps the closed project and ledger as before.

### Added

- **Delete project** on any project that is not live (closed, complete, draft, in review or failed). It removes the project from the library together with its tasks and run history, ledger records, deliveries, standards proposals, ledger file, saved outputs and branch grants, so nothing keyed to its id is left to carry over when the id is reused. The working folder and the files in it are never touched. Close still keeps the project and its ledger; delete is the separate, confirmed step. `POST /api/projects/{id}/delete`.

## [0.6.14] - 2026-10-17

### Added

- **Generate media from MCD** (Agents, Billing & rates, Media models): pick a project folder with `media/slots.json`, a tier and a count, acknowledge the spend, and MCD calls fal.ai with your saved key and saves the results as candidates in the folder. The key never leaves MCD and no code from the project folder is run; every run is recorded in a ledger with its estimate. See `docs/configuration/media-models.md`.

## [0.6.13] - 2026-10-17

### Added

- **Keys and access** guide at the top of Profile, Private credentials: every key with its level (required for basic use, recommended, optional), what it is for, whether it is in place and where to get it. Basic use needs only an agent signed in on this Mac.
- A **key check before a project is created**: if the project's name or brief suggests a key that is not saved (generated video or images), a dialog says what, why and where to get it, lets you paste the key there, and lets you continue without it. Only having no agent at all blocks. `GET /api/keys` and `POST /api/keys/check`. See `docs/configuration/keys-and-access.md`.
- **Media models (fal.ai)** in Agents, Billing & rates: a catalog of the image and video models used for site art and motion, with endpoint id, billing unit, quality tier (draft, standard, premium), notes and fal's listed price where it has one. You can enter your own price per model; blank means fal's pricing page does not list it. It records facts only and limits nothing. `GET /api/media/models` returns it.
- A **fal.ai key** can be saved in Profile, Private credentials (encrypted, write-only, never given to agents). The catalog shows whether one is saved and the key settings to use at fal: the API preset and a list of allowed models. See `docs/configuration/media-models.md`.

## [0.6.12] - 2026-10-17

### Changed

- A Done story can be rerun (**Rerun same story**) while nothing that depends on it has started, so a story that was accepted wrongly, such as art that never got embedded, no longer forces a new project revision. Once a dependent has run, reopening is refused as before because its handoff would be invalidated.
- The coordinator's planning prompt now treats anything judged by looking (pages, art, themes, layout) as needing proof: a file-level verification story (promised files exist, are not empty, are referenced), then a localhost preview checkpoint with a clickable URL per page and state, then the human decision. A requested change returns to the producing story and the same checks, and the preview is stopped only when the operator records approval. The plan reviewer asks for these steps when a plan lacks them. Prompt pack version 9.

## [0.6.11] - 2026-10-16

### Changed

- Spending limits are off by default. The $1 default run budget and host cap are gone, a run no longer needs a reviewed price, and paid routes on Codex, Hermes and OpenClaw start like any other. Paid and unpriced runs record a plain
  disclaimer that MCD does not limit spending and that you should set a credit limit with your provider.

### Added

- **Spending & limits** in Agents, Billing & rates: one place, stored in the app, to turn on a reviewed-price requirement, a per-run dollar cap, or the Claude-only rule for paid runs. See `docs/configuration/dispatch-policy.md`.

## [0.6.10] - 2026-10-16

### Added

- `scripts/probe-agent-capabilities.py` checks what each installed agent can really do in an Edit-mode scratch folder (write files, run a syntax check and a unit test, try git), using MCD's own launch
  arguments, and cleans up after itself. Run it after upgrading an agent runtime or MCD; a CLI change that quietly removes a permission shows up there, not in the middle of a project.

### Fixed

- A Claude story in a scratch-folder project can run its own checks. In Edit mode Claude could write files but was allowed no shell commands unless the project had a repository grant, so a story
  wrote its files and then could not run `node --check` or its tests, and reported itself unfinished (the first story of a scratch project did exactly this). An Edit-mode Claude story without a grant
  can now run test and syntax runners (`pytest`, `unittest`, `py_compile`, `json.tool`, `node --check`, `npm run test/type-check/build`, `vitest`, `bash -n`, `shasum`); git, the network tools and
  arbitrary shell stay denied, and a Read-mode story still gets no shell. The harmless helpers models add to compound commands (`echo`, `printf`, `ls`, `cat`, `wc`, `head`, `tail`, `diff`, `sort`, `test`)
  are allowed too, because a compound command is refused as a whole when any part needs approval.
- The defaults work and security is configured. `MAC_CONTROL_AGENT_PERMISSIONS` (default `working`) lets an Edit story run checks, harmless helpers and package installs (`npm ci`, `npm install`,
  `pip install`) and gives a Codex Edit story the package indexes and GitHub in its sandbox even without a git grant, so a project can finish out of the box. `strict` allows only the commands in
  `MAC_CONTROL_AGENT_EXTRA_COMMANDS` and gives Codex its plain sandbox; `MAC_CONTROL_AGENT_EXTRA_NETWORK_DOMAINS` adds hosts Codex may reach. Git grants and the push and merge denials apply either way.
- A Hermes Edit story is told its task folder first. Hermes' terminal starts in the folder set in its own config, not in the folder MCD points it at, so files written with relative paths could land
  in the wrong place. Verified on Claude, Codex, Hermes and OpenClaw: each writes its files into the task folder and runs its checks.

## [0.6.9] - 2026-10-16

### Changed

- Creating a project is a button push with defaults that work. The working directory now defaults to the scratch area: MCD makes a new private folder for the project, every
  story shares it in order, and there is no repository, branch, branch grant or hook to set up (the usual source of a project that could not run). Name and brief are all the New
  project dialog asks for; the planner, preference, build mode and working directory sit under **Choices (the defaults work)**. Choosing a repository folder is still a specific
  choice and behaves as before, with a branch grant. The consultant chat defaults to the same scratch area, so a brief written in chat creates its folder automatically. The scratch
  area is the managed workspaces folder, which is an allowed working-directory root by default.

## [0.6.8] - 2026-10-16

### Changed

- The project consultant chat and the planner are told how project agents really work, so a brief written in chat plans well: edit versus read mode, coding agents
  cannot run containers, a plain scratch folder is the simplest working directory for a demo (no branch, grant or hook setup) while a git repository needs a branch
  grant, keep plans small and skip stories that only review the plan, and what to do when a free model fails. Prompt pack version 8; a planner prompt you edited under
  `roles/custom` is used as you wrote it.

### Fixed

- A story whose run timed out can be retried again. After a timeout the dispatcher refuses every new attempt (MCD cannot tell what the attempt changed or whether the
  provider is still working), and nothing let you authorize one: Rerun, another free model, Haiku or Luna and Pay all queued the story and the dispatcher failed it
  again with no run and no message. A timed-out task now shows **I reviewed the partial work and want a new attempt**. Ticking it is required for every retry,
  is recorded on the timed-out run and in the project ledger, and covers that run only. Without it the dispatcher still fails closed.
- A returned plan can no longer leave a story that implements or writes documentation read-only. A free planner marked every story of a project Read, so none of them
  could commit. MCD now sets such stories (and only those, never a human or review story) to Edit when the plan comes back, and says so in the project memory so you can
  check each story's Mode before submitting.
- The project page no longer fails with an error when a task depends on a task that has been deleted at the same moment (for example while a closed project's tasks are
  being removed).

## [0.6.7] - 2026-10-16

### Added

- A failed free-model task always has a way out. Besides **Rerun task**, the task panel offers **Try another free model** (another configured `:free` model on the
  same OpenClaw agent), **Use Claude Haiku** or **Use Codex Luna** on your subscription (optionally switching a read-only task to edit mode, with an
  acknowledgement), and **Pay for this task**, a configured paid OpenRouter model for that task only. Each choice is an operator-approved amendment recorded in the
  manifest and the ledger; the price check, budget caps and free-only setting still apply, and no Google BYOK route is added. Go Free for Claude and Codex subscription
  limits is unchanged.

### Fixed

- The Agent tools panel brings its confirmation into view when you click Upgrade or Install. The confirmation used to appear far below the list of tools, so the
  click seemed to do nothing, and the same applies to its notice and error lines.

## [0.6.6] - 2026-10-16

### Fixed

- Closing a project no longer leaves its tasks behind on the board. Closing offers to remove the project's tasks in the same step, a Closed project has
  **Remove tasks from the board** for later, and each queued, Backlog, Review or failed task of a Closed project can be deleted on its own (before, only failed
  ones could). The ledger keeps the handoff, incident and decision entries; the tasks' run history is deleted.
- Leftover queued tasks of a Closed or Complete project no longer block an in-app update.

### Changed

- The planner is told what a sandboxed coding agent cannot run. A Codex story cannot reach the local container engine, so the plan no longer asks an edit story to
  build an image or run a container. Container and pipeline files are planned as an edit story that ends with the files committed and the static checks passing, and
  the build and smoke run are planned as a later verification story for a person or a read-only agent. Prompt pack version 7. A planner prompt you edited under
  `roles/custom` in the data folder is used as you wrote it, so add the same rule to your copy.

## [0.6.5] - 2026-10-16

### Fixed

- An update is no longer blocked by the queued stories of a paused project. A failed story leaves the stories after it queued, project stories cannot be moved
  to Backlog by hand, and pausing the project did not change the count, so the update check stayed blocked until the project finished or was closed. Queued stories
  of a paused project cannot start and are no longer counted. Running tasks, plain queued tasks on the board and the stories of an active project still block, and
  the message now says to pause the project.

## [0.6.4] - 2026-10-16

### Fixed

- A Codex story with a git grant can create its project branch and commit again. The permission profile that replaces Codex's plain workspace sandbox left `.git`
  read-only in current Codex builds, so a story stopped with "could not create its ref under `.git/refs/heads`" before doing any work. The profile now makes `.git`
  writable while the repository's hooks folder and config stay read-only, so an agent can still not rewrite the operator's hooks or credential helper. A test runs
  the real Codex sandbox (when Codex is installed on a Mac) so a future Codex change shows up here and not in the middle of a project. A story stopped this way can
  be retried with **Rerun task**.

## [0.6.3] - 2026-10-16

### Fixed

- A submitted plan no longer stops with "Hermes dispatch order does not exactly match the approved stories." Hermes only chooses the order between orders the approved
  dependencies already allow, so its answer is now advice. A phase key or a repeated key in it is ignored, and an answer that leaves a story out or breaks a dependency
  is replaced by the approved plan's own dependency order, with a note in the project memory saying so. No story, route or scope changes. A project already stopped as
  `dispatch_failed` can be submitted again with **Review & submit**.

## [0.6.2] - 2026-10-16

### Fixed

- Replanning no longer hands you the same plan back. The planner was shown the stories already on the map along with the brief, and a free model returned them
  unchanged even after the brief and the working directory changed (so a Docker project kept its old packaged-app stories and failed the new repository's
  standards). The planning request now has **Plan from scratch**, which keeps the current stories out of the planner's view; it is ticked for you when the current
  plan fails the standards.
- The review and submit dialog is readable. It shows the working directory, preference and build mode as a short facts table, a short explanation, the standards
  check, the stories and the billing notes in folded sections, and the approvals and buttons in a padded, bordered action row, instead of one long unspaced
  column of text.
- The standards check is shown before you submit, with one line per story, and the areas a repository lists are shown once instead of after every story. A plan
  that fails it cannot be submitted from the dialog, and refusals from the server keep their line breaks.
- The panels on a project page (heading, planning progress, repository access, schedule, brief) now have even spacing between them.

## [0.6.1] - 2026-10-16

### Fixed

- Look and feel. The bug report dialog now uses the app's standard padded dialog layout (header with an icon and close button, labelled fields, a bordered
  action row) instead of bare text and stacked buttons, and the preview block and the sent-or-open-GitHub buttons are laid out properly.
- The Updates panels are roomier and clearer: titled Available and Rollback blocks with dividers, padded release and confirmation cards, proper spacing for
  checkboxes and text, bordered action rows with the primary button on the right, and an update progress card with state chips. This covers the packaged
  update panel on both products and the checkout update panel on MCD.
- Every log, command output and exact-text window (update logs, release notes, run and chat live output, agent tool logs, service logs, patches, evidence,
  GitHub request previews and reports) now shares one style: the same padding, border, monospace font, line height and scroll height.
- The new project panels (Repository access for agents, Parallel build) have the same vertical spacing as the others, and the bug report preview says
  "1 email" instead of "1 emails". Housekeeping no longer runs "After hours:" into the next word.

## [0.6.0] - 2026-10-16

New in 0.6.0: a bug icon in the header, repository bootstrap for projects that need a new private GitHub repository, and an opt-in parallel build. Bug
intake, Hermes repository proposals and the parallel auto-accept gate are all off until you turn them on, and a project builds serially unless you switch parallel on.

### Added

- A bug icon in the header. It opens a short form, shows the exact issue that would be sent (with paths, emails, addresses and
  key-shaped text removed and listed), and then either files it on the product's official GitHub repository as your signed-in account
  (through the same guarded GitHub action as other writes, after you confirm) or opens a prefilled GitHub page for you to submit under
  your own account. No token, relay or hosted service is involved. See `docs/configuration/bug-reports.md`.
- Bug intake (off by default, `MAC_CONTROL_BUG_INTAKE_ENABLED`). Issues a maintainer has labelled `bug-report` and `accepted` become one
  read-only triage task each, tagged `release-blocker` (label `break-fix`) or `release-queued`, with the report quoted as untrusted
  evidence. A Profile panel lists new tasks and the reports still waiting for a maintainer's label.
- Build in parallel, a switch chosen when a project is created (off by default; off builds one story at a time in dependency order). On, the planner is told to
  plan branches that change different files, with a `touches` list per editing story and integration stories where branches join (role pack version 6).
  Submission refuses two stories that can run together but overlap, a longest-chain-first build order, a schedule readout (longest chain, best-case
  speed-up, width, and the real overlap once runs finish), integration-story instructions, and an optional lighter gate
  (`MAC_CONTROL_PROJECT_AUTO_ACCEPT_LOW`, off by default) that accepts low-risk stories whose changes stay inside their declared files. See `docs/PROJECTS.md`.
- Repository bootstrap. Hermes can propose a new private GitHub repository for a project (`propose_repository`, behind a new Profile switch), which
  waits in Profile under "GitHub actions waiting for you" with its exact request. Approving creates it under your account, always private, with an
  initial README commit, and adds it to the install's GitHub list. A project's "Repository access for agents" form grants agents one branch,
  `project-<id>/<name>`, never main. The planner starts a plan with the approval and setup steps when a repository is missing (role pack version 5).
  See `docs/configuration/repository-bootstrap.md`.
- A "Delivering a containerized web app, local first" guide and a paragraph in the coordinator context (role pack version 4): a private
  repository created first, a pipeline on Linux runners that builds and tests the image, a local run on Colima, and repository setup
  planned as the first step with the repository creation, first push and secrets left to a person.
- A Discord alert when a project's planning or story hand-out stops after its run succeeded, for example when the plan is refused for a
  missing field or a bad dependency. Until now only failed runs alerted, so a plan that came back and then failed validation was
  silent. One alert per project, revision and reason; turn it off with `[projects] enabled = false` in `alerts.toml`.

## [0.5.5] - 2026-10-16

### Fixed

- A failed project task can be deleted as soon as its retry is queued or running. Retrying from Projects creates a new task, and the old
  failed one used to stay greyed out until the retry finished, which looked like a duplicate you could not remove. The retry itself stays
  protected, a lone failed task is still kept (it holds the only record), and the project ledger notes the deletion.
- The consultant no longer ends every reply with another question. Once you say you are done it confirms and waits, and the brief it
  writes has no closing question: anything still undecided becomes a stated assumption or a human decision story (or is dropped if it
  does not change the plan), so it reaches the coordinator as work instead of a dangling question.
- The planner is told that every story needs its instructions in the description field. A free planner returned a story with scope and
  acceptance but no description, and planning stopped with "needs instructions". (Coordinator role pack version 3.)
- Planning no longer stops with "Dependencies must connect different stories in this project" when the planner orders phases against each
  other or makes a story depend on its own phase. Those links are dropped from planner proposals (story order is kept; a dependency on a
  key that does not exist is still refused, and your own edits are checked as written). Because the saved plan is read again by **Resume
  saved plan**, a project that failed this way can continue from the saved proposal without another planning run.

## [0.5.4] - 2026-10-16

### Fixed

- Planning runs and board tasks on the default free model now start too. 0.5.3 fixed new chats; a project plan run, a task made from a form
  or an older saved task still carried the generic `openrouter/free` and was stopped with `PRICE_UNKNOWN` ("Budget check stopped the
  run"). The dashboard now replaces that default with the free model Hermes or OpenClaw is set up with when a task is created or edited,
  when a plan is requested, and when a saved task starts, so retrying a task that failed this way works without editing it. A model you
  name is never replaced, and a paid default is never chosen for you. Your saved keys were never involved.

## [0.5.3] - 2026-10-16

### Fixed

- Chats with Hermes or OpenClaw on the default model now start. The default, `openrouter/free`, is a generic name that neither agent
  lists, so the dashboard refused every new chat with `PRICE_UNKNOWN` (0.5.2 made that refusal readable; this removes the cause). A new
  chat on that default now uses the free model the agent is set up with (its own default, for example the one `hermes setup` chose),
  shown on the chat as the model in use. A model you pick by name is never replaced, and a paid default is never chosen for you. A
  chat created earlier that has not run yet is corrected the same way when you send its first message.

## [0.5.2] - 2026-10-16

### Fixed

- The project consultant's first message no longer waits for an approval nobody knew to give. The consultant opens with long guidance and
  your installation's standards, which mention releases and deploys, and the approval check read all of it as if you had asked to
  publish something. The guidance now travels as background beside your own words, and only your words are checked. The chat shows
  your message with a note that background was sent with it, and a "Sending your goal" line while the first message goes out.
- The project consultant now works as a conversation. It answers what you ask, asks a few clarifying questions at a time, and keeps going
  until you choose **That’s enough, write up the plan**, which asks for the brief from the whole discussion and opens it for you to edit
  before anything goes to the coordinator. The chat no longer shows the consultant’s instructions or your installation’s background.
- A chat on a model the dashboard has no reviewed pricing for (for example Hermes on `openrouter/free` when Hermes does not list that
  model) no longer looks sent and then fails with `PRICE_UNKNOWN` in the bubble. The dashboard now says so before the conversation
  starts: which agent and model, that the route has not been reviewed, and which free models Hermes is set up with so you can choose
  one in Profile, AI defaults. No empty thread is left behind.

## [0.5.1] - 2026-10-16

### Added
- After-hours housekeeping. Set `MAC_CONTROL_HOUSEKEEPING_AUTO` to the kinds you want cleaned up overnight (`stale_update_helper`, `stale_approval_wait`, `old_update_backup`) and the server applies exactly those fixed actions once a day inside a window (default 1 to 5 local time). Off by default. Each finding is re-checked at that moment, a database backup is taken before any row changes, nothing runs during an update, and every action is audited as `after-hours`. The Housekeeping panel shows the last run; Hermes can read and explain the status.
- A new housekeeping finding, "Finished update helper still loaded", for update helper jobs left registered with launchd after their update.

### Fixed
- Remove on the Services page failed for jobs started with `launchctl submit` (the update helpers) with "Boot-out failed: 3: No such process". Remove now uses `launchctl remove`, which works for them, with the newer command as a fallback; Run now and Restart gain the matching fallbacks.
- Update helper jobs piled up on the Services page, each showing as running with a process that no longer exists. MCD now unloads a finished helper automatically about a quarter of an hour after its update (never while an update is running; `MAC_CONTROL_REAP_UPDATE_HELPERS=false` switches it off), and the helper process now ends itself explicitly.
- Every update logged "warning: ... has no dated CHANGELOG section" even when the section was there: `grep -q` closed the pipe and the upgrade script's strict mode counted the writer's broken pipe as a failure. The check now reads the whole file.
- The Services Actions column is wider so the buttons and the explanation do not stack into a tall block.

## [0.5.0] - 2026-10-15

### Added
- Coordinator scorecard, in a new section of the Telemetry page. Every approved plan is scored by fixed checks (schema, the job envelope, estimates against size, checkable acceptance criteria, bounded scope, dependencies, route reasons, no stories too big to run, a review for high-risk work, and the standards' floors), compared with what the coordinator returned (how many nodes a person added, removed or changed) and recorded with the planner, the Delegator and the coordinator wording in effect (a version label such as `v2`, `+custom` for your own copies, and a hash). The page shows plan score by planner and by wording with edits per plan, first-pass completion and estimate error, so a change can be compared with the one before it. Eight fixed, general briefs and a scoring route let you try any model or wording change on the same plans. See `docs/configuration/coordinator-scorecard.md`.
- A weekly model watch (off by default; `MAC_CONTROL_MODEL_WATCH_ENABLED=true`). It reads OpenRouter's public model list and, only when something is new, leaves one Backlog card with the sources and exactly what differs: first, models your catalog lists as free that are no longer free, then new free models and changes. It edits nothing: adopting or dropping a model stays a reviewed change. The Models section shows when it last ran. See `docs/configuration/model-profiles.md`.
- Service actions on the Services page: **Why** (a plain explanation, the safest next step and the job's own log as evidence), **Run now**, **Restart** and **Remove** (unloads the job for this login; the plist is untouched; you type the label to confirm). Only listed services can be acted on, the dashboard's own service is protected, and every action is audited. See `docs/configuration/service-actions.md`.

### Changed
- Continuous integration now runs the macOS API tests once per merge to main (and on demand) instead of on every pull request push, and cancels superseded pull request runs. macOS runners bill at ten times the Linux rate; Linux still runs on every pull request, and every change is tested on a Mac before it is proposed.

## [0.4.14] - 2026-10-15

### Changed
- The project consultant chat now starts with the same knowledge a plan run gets: how the software is delivered, which agent runtimes are installed here and the spending policy, the standards that apply to the chosen working directory, the methods and practices (development practice, hosted and packaged delivery, application security) and the track record of the models it could recommend. It writes the brief so the coordinator can plan from it directly (approach and methods, risks by standards area, security considerations, model and route considerations). You can keep your own copy of any guide in the data folder. It is advice for the conversation and authorizes nothing; if it cannot be read the chat starts without it. See `docs/project-consultant.md`.

## [0.4.13] - 2026-10-15

### Added
- The coordinator now uses model profiles. A planning request includes a compact paragraph on the models it may choose (free or paid, context, tool support, and the track record here by kind of work, with unproven stated plainly), and the submit review shows non-blocking route advice for each story: a proven poor record for that kind of work, no listed tool use for work that edits files, or an unproven model on medium or high risk work. The gates, risk floors and approvals still decide; your own coordinator wording keeps working. See `docs/configuration/model-profiles.md`.

## [0.4.12] - 2026-10-15

### Added
- Model profiles, in a new Models section of the Telemetry page: what each model can do (free or paid, context size, tools, structured output, reasoning, price), how it has done in your own runs (runs, success rate, median time, cost, by kind of work, with a model shown as unproven for a kind until it has 10 runs) and notes people add with a source and a date (stale after 90 days). A Refresh free models action reads OpenRouter's public model list and shows what is new, what is no longer free and what changed, without editing your price catalog or any route. MCD ships no opinions about which model is better at what. The last read and your notes are kept across updates, and `MAC_CONTROL_MODEL_REFRESH_ENABLED` can switch the refresh off. See `docs/configuration/model-profiles.md`.

## [0.4.11] - 2026-10-15

### Added
- Ask Hermes to add to a repository's standards. With the new Profile switch on, Hermes can read a project's standards and propose an addition to the repository's standards file: a risk area, a check, a security bullet or a tightening rule. The server proves it is only an addition (nothing removed, reworded, lowered or loosened) and shows you the exact diff on the project page. Approving creates a new branch in the repository for you to review and merge; your current branch and files are not touched and nothing is pushed. See `docs/configuration/standards.md`.

## [0.4.10] - 2026-10-15

### Added
- You can keep your own coordinator wording across updates. Copy a file from `packs/roles/delegator/` into `roles/custom/` in your data folder and edit it: your copy is used instead of the shipped one, survives every update, and a copy that would break planning (a dropped placeholder, a stray `$`, empty or unreadable) is ignored in favour of the shipped text. The roles status lists customized and ignored files.
- A guide, `docs/configuration/upgrades-and-your-data.md`, says what an update keeps, replaces and never touches: settings, the database, preferences, credentials, the coordinator assignment and guidance, standards, project memory, and what your agents know.

### Fixed
- Agent settings are now covered by tests for every agent (Claude Code, Codex, Grok, Hermes, OpenClaw): installing, updating, rolling back or removing a managed agent tool, applying role guidance and starting a run leave each agent's own settings, credentials and memory untouched. The guide says exactly what MCD writes into an agent's folder (only the marked guidance block).
- A profile saved by a newer version (for example after a rollback) no longer breaks the profile page in an older one: preferences this version does not know are ignored when loading, and missing ones take their defaults.

## [0.4.9] - 2026-10-15

### Changed
- Repository standards now shape plans. When a project's repository has `docs/development/standards.md`, the planner is told the repository's areas and their minimum risk, every story's `area` must be one of them, its risk may not be below the area's minimum, and a high-risk story may not use a free-only route. A plan that breaks these is refused at approval with the reasons. A missing or unreadable file still only warns. See `docs/configuration/standards.md`.
- Starter standards: MCD now ships general standards, so a project is useful out of the box even when its repository has none. They cover areas with a minimum risk, checks for the definition of done and a security checklist for high-risk stories, plus plain guides on application security, development practice and delivering hosted and packaged apps. They apply when a repository has no standards of its own, you can change them by placing your own copy in the data folder, and the project page says which standards apply. See `docs/configuration/starter-standards.md`.
- The repository's checks (its Definition of done table) are frozen on the approved plan revision and added to the definition of done of every agent story that writes, so the agent has to run and report them. The Delegator's planning guidance now also explains how to choose area and risk and to cite the standard in the route reason.
- Telemetry can be cut by property (the standards' property the plan was approved under): a Property filter and a "Work by property" chart with each property's first-pass rate and median time.

## [0.4.8] - 2026-10-15

### Added
- A reference page, `docs/development/distribution.md`, for how this product reaches users: it is packaged code users pull from public releases, not a hosted service. It covers the steps from changelog and version to tag, signed package, draft verification and publishing, what makes a version offered to users, what users do, and what to do about a bad release. The Delegator's guidance now includes this model, and treats publishing a release as at least a medium-risk act.
- Repository standards: a project now reads `docs/development/standards.md` from its working directory, shows on the project page which standards it is working under (the property, the number of areas and checks, and the file's hash), and records that on each approved plan revision. The two tables in the file (Definition of done, Risk by area) are parsed by fixed code. A missing or unreadable file is a warning and planning goes on without it. Nothing is fetched and nothing outside the working directory is read. See `docs/configuration/standards.md`.

## [0.4.7] - 2026-10-15

### Added
- Telemetry: a Jobs and telemetry page that shows how work is going by job (one approved plan revision), kind, risk, size, route, who it is assigned to (a person or an agent), agent and model. It shows unassigned, in progress, waiting for you, completed, estimates missing and failed work; as charts you can read at a glance (donuts for workload by status and by route; stacked bars for work by assignee, by job, by model and by kind; completed per week; median time per kind), with the numbers on hover. The detailed tables (jobs, agents and models with success rate, median time, tokens, reported cost, API-equivalent cost and how often a different model served a run than the one requested, and kinds of work) are folded away until you open them. Filters narrow everything at once. It is read-only and computed from the existing records. See `docs/configuration/telemetry.md`.

## [0.4.6] - 2026-10-15

### Added
- A standard job envelope on every planned story, the foundation for tracking jobs and their telemetry. A job is one approved plan revision. Each story carries a work kind, size, risk, estimate and a one-sentence reason for its route; the server derives the job and the route tier (free, subscription, api or human) and adds standard tags (`job:`, `kind:`, `size:`, `risk:`, `tier:`, `area:`). A plan without the envelope is refused at approval and the message names the gaps. Cards made by hand are unaffected. The card detail shows the envelope and why the route was chosen. See `docs/configuration/job-envelope.md`.
- The Delegator role pack now tells the planner how to fill the envelope and when a free route is safe and when to escalate to a foundation model.
- Tags may contain a colon.
- Human tasks can name the user they are assigned to (`assignee_user`, empty = unassigned), so work is assigned to a person or to an agent. The card detail shows "Assigned to"; plan stories for a human can carry it too.

## [0.4.5] - 2026-10-15

### Added
- Housekeeping in Profile: leftovers the server finds by fixed rules, which only you can resolve. First two kinds: runs left in "awaiting approval" on stories that are already done (they used to block updates), and old update backups beyond the newest three and 30 days. Each finding is re-checked when applied, the database is backed up first, every action is audited, and nothing changes without your confirmation.
- Hermes can read the findings and propose a fix on a free model (new Profile switch, off by default). It cannot change anything: its proposal waits for your approval, and only that approval makes the app act on exactly the findings frozen in the proposal. See `docs/configuration/housekeeping.md`.
- The Updates panel points to Housekeeping when an update is blocked by an approval wait.

## [0.4.4] - 2026-10-15

### Fixed
- An update is no longer blocked by approval waits that nobody can decide. A run left in "awaiting approval" on a story that is already done or failed (a later run completed it) was counted as a pending human decision forever, so the Updates panel and the packaged updater refused to start. Only waits on stories that are still open, or on no story, block an update now.

## [0.4.3] - 2026-10-15

### Added
- Opt-in sharing of the OpenRouter key saved in Profile with Hermes and OpenClaw, so it is not typed into each agent (as in RCD 0.3.6). Off by default, one operator per installation, saved key wins over the agent's own. The key is supplied only in the environment of Hermes and OpenClaw runs, scrubbed from anything they print, and never given to Claude Code, Codex or Grok. Paid models still follow the dispatch policy. Turning it off or removing the key stops it at once. See `docs/configuration/saved-openrouter-key.md`.

## [0.4.2] - 2026-10-14

### Fixed
- The release package builds again. The signed package for 0.4.1 was refused by the content scan because the source-update code spelled out the SSH form of the GitHub address, which looks like an email address. It is now assembled at run time, and a test runs the release content scan over the packaged source so this cannot reach a tag again. 0.4.1 was tagged but never released; 0.4.2 carries everything in it.

## [0.4.1] - 2026-10-14

### Fixed
- The one-click update now works on a checkout that has no `origin` remote, which is how a production driver is usually kept: it fetches the release from the official repository directly. A remote that points anywhere else is still refused.
- The Updates panel is easier to read: clearer spacing and headings, a plain facts list, separated buttons, the exact release and commit shown before you confirm, numbered progress steps, and the manual steps folded away when the one-click update is available.

## [0.4.0] - 2026-10-14

MCD reaches the 0.4 feature level. The new item is specific to MCD running from a source checkout; RCD updates from its signed package and has no equivalent.

### Added
- One-click, operator-approved update for MCD running from a source checkout. The Updates page checks the official stable release, shows the exact tag, the commit its signed manifest names and the release notes, and updates only after a separate confirmation. The signature is verified independently, the tag must point at the signed commit, and the existing reviewed upgrade script does the work (clean-tree check, data backup, drain check, exact commit and version health check, automatic rollback, private log). A detached helper survives the service restart and the page reports success, failure or rollback. Forks, modified checkouts and unsupported hosts are refused with the reason; packaged installs keep their signed updater. See `docs/configuration/source-update.md`.
- `MAC_CONTROL_LAUNCHD_LABEL` setting so the app knows its LaunchAgent label.

## [0.3.1] - 2026-10-14

### Added
- First production release with signed installer manifests and a committed public verification key for both products.
- Project consultant conversation in a glass panel below the project brief controls. Refine goals, phases, stories, scope, definitions of done and dependencies, then review an editable brief before submitting it to Hermes coordination. Existing planning and execution approvals remain required.
- Profile AI defaults start new consultant chats, agent chats, task forms and project planning with Hermes and OpenRouter free. Installed membership CLI/model routes are configurable, with settings links and help guidance. Existing conversations and approved routes retain their choices.

### Fixed
- OAuth setup uses installation-specific paths and explicit host origins; shared client JSON no longer imports unrelated callbacks. Generic examples and private-address disclosure keep personal endpoints out of standard setup.
- Wizard links missing agents to runtime installers and explains install, native configuration and readiness refresh. Saved OpenRouter keys no longer trigger another entry form; spending checks remain available.
- Installer helper status resumes after navigation, retries temporary failures, updates every three seconds while active, and shows its log below the matching runtime's buttons. Completed logs remain available.
- Raspberry Pi wizard prerequisites match the packaged Python 3.11 runtime.


## [0.3.0] - 2026-10-13

- Agent tools recognizes existing native installs, shows current versions and offers verified upgrades. Claude Code pin updated to2.1.299 and Hermes to0.22.0.

- Project Model lock stops failed tasks without automatic retries or equivalent-model failover; default behavior retains reviewed alternatives. Clean Mac/Pi OS install instructions are included.

### Added
- Matching lower-cost planning tiers, operator-reviewed paused-project retiering and repair of explicitly
  incomplete read-only story assignments, preserving scope and execution gates.
- Header version and commit tags remain visible on small screens; release footer information matches
  across products with product/owner, environment, API/web commits and modified status.
- Operator-confirmed managed installers for Claude Code, Codex CLI, Grok Build, Hermes and OpenClaw,
  with pinned downloads, update/remove/rollback, clean install environments and platform privilege restrictions.
- Agent roles with one assignable Delegator, generic starter guidance, managed instruction-block previews,
  private backups, rollback and interrupted-assignment recovery. In-progress pipelines keep their approved
  Delegator and model; a changed assignment requires new coordination review.
- OpenRouter/Hermes free-first setup guidance, platform worker choices and native membership prerequisites.
  Free-only planning can use a reviewed free Delegator route without a subscription CLI. Membership access,
  provider API charges and Google credit eligibility are explained separately.
- Grok Build is a supported agent, next to Claude Code, Codex, Hermes and OpenClaw: tasks, chat, project story
  agent and approved fallback, on an eligible Grok membership only (the CLI has no dollar cap, so an API route is
  refused). Runs are confined: telemetry and trace upload off, a filesystem sandbox, git push and merge denied.
  xAI prices are in the price catalog and the price checker reads docs.x.ai. See `docs/configuration/grok.md`.
- Settings, Updates can now look for a newer release on GitHub. **Check for updates** reads the public
  release list and shows the release notes as plain text; it downloads nothing and changes nothing.
  **Download and verify** fetches the release into the private inbox once you paste its manifest SHA-256
  from the release page and confirm. **Install** asks for a second confirmation that shows what changed in
  that version, and **Roll back** returns to the previous version. The changelog of a staged version stays
  visible in Settings until you install it.
- A macOS package, `mcd-<version>-darwin-arm64.tar.gz`, and `scripts/install/bootstrap-mcd.sh` to install it
  for the first time under launchd. The script checks the package against a digest you pin before it
  touches anything and refuses to replace a running dashboard, a listening port, an existing install or a
  data folder that already holds a database.
- A draft release workflow for macOS arm64 that builds the package from a tag and drafts the release with
  the notes from this changelog. It cannot sign a release until a signing key is added to the repository,
  and it fails before publishing anything until then. `scripts/release/publish-release.sh --package`
  creates only the tag for it and refuses without the key.

### Changed
- MCD works with any mix of agents installed. Setup readiness needs any one subscription CLI and any one of
  Hermes or OpenClaw instead of all of them, a new project story starts on an agent that is installed, and the
  story agent picker marks agents that are not installed. A test runs every one of the 32 combinations.
- When a new version fails its health check, the rollback now starts the previous version even if launchd
  had disabled the service or answered a bootstrap with a transient error after the failed version
  crash-looped.
- An installed package reports the commit it was built from instead of "unknown".

### Fixed
- Rollback restores the previous release link. Install and rollback refuse incompatible database schemas and show the reason. Notes-only releases explain that no installable package is available.
- The price catalog was missing from the release package, so an installed build could not start. A test now
  fails if any data file under `apps/api` is missing from the package list.
- The release content scan no longer reads a binary-like run in a minified web bundle as an e-mail address.

## [0.2.7] - 2026-10-13

### Changed
- "Unpriced" now means one thing: a model was used and has no recorded price. Runs that recorded no tokens
  and no cost (refused by the price gate, turned away at a usage limit, cut off before the model answered)
  are no longer usage records, so they are neither priced nor counted as unpriced. This replaces the 0.2.6
  rule that priced some of them at 0.
- A model used without a recorded price is named next to the unpriced count on the Agents page and the
  Overview ("no price for gpt-x"), as the signal that the price catalog needs updating.

### Added
- `scripts/pricing/check.py --used` lists the models used this month that the catalog has no price for and
  what the provider pages say about them; `--used --add` adds the ones the pages list.

## [0.2.6] - 2026-10-13

### Changed
- Runs that never reached a model, because the price gate refused them or the provider turned them away at
  its usage limit, are priced at 0 instead of counted as unpriced. A run cut off by a restart, or a failure
  with no stated cause, still stays unpriced, because it may have used tokens.
- Scheduled monitor jobs, which never call a model, are no longer counted as usage records.

## [0.2.5] - 2026-10-13

### Added
- Tasks list has a Model column. It shows a condensed model name (for example `inkling · free`), the
  model that actually ran when there is a run and the requested one otherwise; hover for the full id.
- Price catalog (`apps/api/pricing_catalog.json`): the recent models of each platform (OpenAI/Codex,
  Anthropic/Claude, Google, OpenRouter free routes) with their published standard prices, long-context
  tiers and dated changes. `scripts/pricing/check.py` compares it with the providers' pages, reports
  differences and new models, and can write the changes back with `--apply`. See
  `docs/configuration/pricing-catalog.md`.

### Changed
- API-equivalent prices now cover every model in use, read from the catalog instead of being typed into
  the code. Newly priced: GPT-5.6 Sol and Luna, GPT-5.5, GPT-5.4, Gemini 2.5 and 3.x, Claude Fable 5 and
  5.1, Opus 4.5, 4.7 and 4.8 and Sonnet 5; GPT-5.6 Terra now has its published long-context tier instead
  of a cut-off. Prices were checked against the provider pages on 2026-10-13.
- OpenRouter models ending in `:free` are priced at 0 (shown as a free model) even when a run reports no
  token counts, so they no longer count as unpriced. A gateway or vendor prefix on a model id no longer
  hides its rate.

## [0.2.4] - 2026-10-13

### Added
- Close project: ends a project that will not be finished, with a reason kept in its ledger. It is shown
  as Closed, never Complete, no new story starts, and its failed tasks (and those of completed
  projects) can be removed from the board while the ledger keeps their record.

### Changed
- Publishing a release scans the commits being released with gitleaks and refuses on any finding.

## [0.2.3] - 2026-10-13

### Added
- Failure mining: Hermes can answer "what has been failing and why?" in Discord. It reads failed runs
  classified by cause (subscription limit, price gate, permission, gateway, incomplete handoff, test
  failure and more), counts by agent, model and project, the errors that repeat, the cards still Failed,
  and a single run's error, handoff excerpt and log tail. Read only, with credentials, addresses and
  e-mail removed and every field bounded, and behind its own switch in Profile.

## [0.2.2] - 2026-10-13

### Fixed
- The Mac and Overview pages show the macOS software-update panels again. A newer route had taken over
  `/api/updates`, so those panels received the wrong data. The application updater now lives at
  `/api/app-updates`, and a test fails if two routes ever share a method and path.
- After a crash or restart, MCD stops a leftover agent process more reliably. It now recognises the
  process even when a launcher rewrites its name (a symlinked or script-run CLI, or Python on macOS), so
  an agent is not left running and started a second time.
- A handoff that says "Status: incomplete", "this story is incomplete" or "the evidence pack is
  incomplete" is no longer accepted as finished work.

## [0.2.1] - 2026-10-13

### Changed
- GitHub settings: tick repositories from a checklist loaded from the account instead of typing
  names. Saved repositories are pre-ticked, the list can be searched, and a repository from another owner
  can still be added by name.

### Fixed
- A failed coordination, plan or dispatch card that another card already carries can be deleted, not
  only duplicate stories, so a leftover duplicate no longer sits in Failed forever.
- The GitHub page names the repository that has a problem and why (not found, access refused, or
  temporarily unreadable) and keeps showing the others. One misspelled repository no longer blanks the
  page or blames your login.
- Saving the GitHub settings refuses a repository name that does not exist and suggests the closest
  match, such as `rbp-control-dashboard` for `rpd-control-dashboard`.

## [0.2.0] - 2026-10-13

### Added
- A release flow: release notes generated from this changelog, a script that publishes the GitHub
  release for a committed version, and a one-command upgrade of the running app to a tag with a backup,
  an exact-commit health check and automatic rollback.
- Branch-scoped git access for project agents: operator grants, commit and push gating hooks, and a
  credential helper limited to the MCD and RCD repositories.
- Subscription limits: when a Claude Code or Codex limit lifts is read from the CLI's own message and
  shown once, with a one-click option to send waiting stories to the approved alternate of the same
  grade, and a status request through Hermes on Discord.
- A project ledger file holding the full, uncompacted history that story prompts point to.
- A "modified" marker in the footer when a running build differs from the commit it names.

### Changed
- Story context is about a third smaller: stable parts first for prompt caching, digests of earlier
  handoffs, and only the decisions that concern the story. Nothing is lost; the full text is in the ledger.
- The footer takes the product and owner from the running app, so MCD and RCD share one footer.

### Fixed
- A failed project story that another card already carries can be deleted instead of staying on the
  board as an unneeded duplicate.

## Development history

Before versioned releases the work was grouped into phases. These notes describe what each phase added.

### Phase 1 — Skeleton (Oct 2026)
- FastAPI backend skeleton (`serve.py`) with health endpoint.
- Vue 3 frontend shell with sidebar, top bar and placeholder panels.
- Python 3.12 virtual environment and pinned dependencies.
- LaunchAgent template (`com.operator.mac-control.plist`) with boot/reload logic.

### Phase 2 — Monitoring and service health (Oct 2026)
- Collector: CPU, memory, disk, network and uptime sampling.
- Temperature and power via `macmon`; no sudo required.
- Services panel: custom LaunchAgents and LaunchDaemons with exit/status flags.
- Overview and Mac health panels with live charts.
- Footer branding (`© {year} mac-control · Bamcio LLC`) plus release labels.

### Phase 3 — Board, dispatch and approvals (Oct 2026)
- Kanban board: Backlog, Queued, Running, Review, Done, Failed.
- Agent adapters for Claude Code, Hermes, Codex and OpenClaw.
- Task execution approvals and operator handoff review; adapter sandboxing and policy coverage vary by agent.
- Agents panel with per-agent runs, tokens and cost totals.

### Phase 3b — Agent chat and MCP (Oct 2026)
- Persistent chat threads per agent with session resume.
- Read-only MCP server listings (`claude mcp list`, `hermes mcp`, `codex mcp list`, `openclaw mcp`).
- MCP add/remove requires approval through the dashboard Review step.
- MCP integration setup and verification remain specific to each installation.

### Phase 3c — Branding, vertical board, human tasks (Oct 2026)
- Brand: M-shaped pulse logo, favicon, manifest and themed icons.
- Vertical task board with status groups, filters and lanes.
- Human tasks (assignee "You"), tags, dependencies, estimates and definitions of done.
- Glass-styled chat panels with backdrop blur and token-based colors.
- Agent explorer, native usage accounting and subscription billing.

### Phase 4 — Google sign-in and access (Oct 2026)
- OIDC login via Google account; allowlist enforcement; session cookie.
- Local admin recovery token (mode 600) for lockouts.
- Private HTTPS access through Tailscale Serve; installation ports are configurable.
- OAuth credentials and host configuration remain outside distributable source and documentation.

### Phase 5 — Look and feel (Oct 2026)
- Blue glass theme with gradient actions, accessible dropdown menus and keyboard navigation.
- Light/dark mode toggle (persistent per device/browser).
- Screenshot reference library for every section and settings screen.

### Phase 6 — GitHub and ops reports (Oct 2026)
- Read-only GitHub panel (`gh api --method GET`): repos, PRs, issues.
- Ops reports viewer (read-only, with historical warnings preserved) for the Hermes cron archive and the configured ops-reports directory.

### Phase 7 — Alerts and stability (Oct 2026)
- Durable failure alerts through Hermes with outbox and crash-loop detection.
- Live-service preview safeguards keep project previews separate from the dispatcher.
- Service restart and uptime evidence is installation-specific; release notes do not imply continuous uptime.


### Phase 8 — Projects, profiles and shared handoffs (Oct 2026)
- Editable project maps, story assignments, prerequisites and shared execution context.
- Centered Balanced assignment preference and editable agent/model recommendations.
- Subscription-first planning and explicit paid-route approval; provider limits remain visible.
- Optional Discord planning connection and profile preferences with encrypted write-only credential storage.
- Direct task approval actions and explicit handoff review before dependent stories proceed.

[0.3.0]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.3.0
[0.6.72]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.70...v0.6.72
[Unreleased]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.90...HEAD
[0.6.67]: https://github.com/gptkiosk/rbp-control-dashboard/compare/v0.6.66...v0.6.67
[0.6.66]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.65...v0.6.66
[0.6.65]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.64...v0.6.65
[0.6.64]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.63...v0.6.64
[0.6.63]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.62...v0.6.63
[0.6.50]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.49...v0.6.50
[0.6.49]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.48...v0.6.49
[0.6.48]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.47...v0.6.48
[0.6.29]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.29
[0.6.28]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.28
[0.6.27]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.27
[0.6.26]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.26
[0.6.25]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.25
[0.6.24]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.24
[0.6.23]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.23
[0.6.22]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.22
[0.6.21]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.21
[0.6.20]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.20
[0.6.19]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.19
[0.6.18]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.18
[0.6.17]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.17
[0.6.16]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.16
[0.6.15]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.15
[0.6.14]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.14
[0.6.13]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.13
[0.6.12]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.12
[0.6.11]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.11
[0.6.10]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.10
[0.6.9]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.9
[0.6.8]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.8
[0.6.7]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.7
[0.6.6]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.6
[0.6.5]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.5
[0.6.4]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.4
[0.6.3]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.3
[0.6.2]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.2
[0.6.1]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.1
[0.6.0]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.0
[0.5.5]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.5.5
[0.5.4]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.5.4
[0.5.3]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.5.3
[0.5.2]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.5.2
[0.5.1]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.5.1
[0.5.0]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.5.0
[0.4.14]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.14
[0.4.13]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.13
[0.4.12]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.12
[0.4.11]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.11
[0.4.10]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.10
[0.4.9]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.9
[0.4.8]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.8
[0.4.7]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.7
[0.4.6]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.6
[0.4.5]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.5
[0.4.4]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.4
[0.4.3]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.3
[0.2.7]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.2.7
[0.2.6]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.2.6
[0.2.5]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.2.5
[0.2.4]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.2.4
[0.2.3]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.2.3
[0.2.2]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.2.2
[0.2.1]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.2.1
[0.2.0]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.2.0

[0.4.2]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.2
[0.4.1]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.1
[0.4.0]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.4.0
[0.3.1]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.3.1
[0.6.31]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.31
[0.6.32]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.32
[0.6.33]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.33
[0.6.35]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.35
[0.6.36]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.36
[0.6.37]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.37
[0.6.30]: https://github.com/gptkiosk/mac-control-dashboard/releases/tag/v0.6.30

[0.6.38]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.37...v0.6.38
[0.6.39]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.38...v0.6.39
[0.6.40]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.39...v0.6.40
[0.6.41]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.40...v0.6.41
[0.6.42]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.41...v0.6.42
[0.6.43]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.42...v0.6.43
[0.6.44]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.43...v0.6.44
[0.6.45]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.44...v0.6.45
[0.6.46]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.45...v0.6.46

[0.6.47]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.46...v0.6.47
[0.6.51]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.50...v0.6.51

[0.6.52]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.51...v0.6.52

[0.6.56]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.55...v0.6.56

[0.6.55]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.54...v0.6.55

[0.6.54]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.53...v0.6.54

[0.6.53]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.52...v0.6.53

[0.6.60]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.59...v0.6.60

[0.6.61]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.60...v0.6.61

[0.6.62]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.61...v0.6.62

[0.6.68]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.67...v0.6.68

[0.6.69]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.68...v0.6.69

[0.6.71]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.70...v0.6.71
[0.6.70]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.69...v0.6.70

[0.6.104]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.103...v0.6.104
[0.6.103]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.102...v0.6.103
[0.6.102]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.101...v0.6.102
[0.6.101]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.100...v0.6.101
[0.6.100]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.99...v0.6.100
[0.6.99]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.98...v0.6.99
[0.6.98]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.97...v0.6.98
[0.6.97]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.96...v0.6.97
[0.6.96]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.95...v0.6.96
[0.6.95]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.94...v0.6.95
[0.6.94]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.93...v0.6.94
[0.6.93]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.92...v0.6.93
[0.6.92]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.91...v0.6.92
[0.6.91]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.90...v0.6.91
[0.6.90]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.89...v0.6.90
[0.6.89]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.88...v0.6.89
[0.6.88]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.87...v0.6.88
[0.6.87]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.86...v0.6.87
[0.6.86]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.85...v0.6.86
[0.6.85]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.84...v0.6.85
[0.6.84]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.83...v0.6.84
[0.6.83]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.82...v0.6.83
[0.6.82]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.81...v0.6.82
[0.6.81]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.80...v0.6.81
[0.6.80]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.79...v0.6.80
[0.6.79]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.78...v0.6.79
[0.6.78]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.77...v0.6.78
[0.6.77]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.76...v0.6.77
[0.6.76]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.75...v0.6.76
[0.6.75]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.74...v0.6.75
[0.6.74]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.73...v0.6.74
[0.6.73]: https://github.com/gptkiosk/mac-control-dashboard/compare/v0.6.72...v0.6.73
