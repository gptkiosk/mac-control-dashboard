# Antigravity CLI (`agy`) — Google AI Pro

Google Antigravity CLI (`agy`) is Google's terminal coding agent. MCD and RCD run it like Claude Code, Codex, or Grok Build: as a task or chat agent, as a project story agent, and as an approved fallback route.

## Set it up

1. Open **Settings → Agent tools** and install **Antigravity CLI**. The managed installer pins the official Google Cloud Storage archive version, size, and SHA-256 for Apple Silicon (`darwin-arm64`) and Raspberry Pi / Linux ARM64 (`linux-arm64`) and verifies `agy --version` after install.
   - Manual vendor installer (if you prefer installing outside the dashboard):
     ```sh
     curl -fsSL https://antigravity.google/cli/install.sh | bash
     ```
2. Sign in on the host by running `agy` and completing Google sign-in with your **Google AI Pro** account. Configuration is stored in `~/.gemini/antigravity-cli/settings.json`; MCD never reads or stores your credentials.
3. Open **Settings → AI & models → Accounts → Billing & rates**, set **Antigravity CLI** to **Subscription** (e.g., `$20/mo` for Google AI Pro), and save. Until then MCD refuses to start it.
4. Binary discovery checks `PATH`, `~/.local/bin/agy`, and the managed tools bin directory. Override with `MAC_CONTROL_AGY_PATH` only if installed elsewhere.

## Billing: subscription only

Like Grok Build, the Antigravity CLI has no per-run dollar cap flag, so MCD cannot bound an API-billed run and refuses it (`BUDGET_UNENFORCED`). Once you save **Subscription** for Antigravity CLI (Google AI Pro), MCD classifies `agy` routes as subscription routes.

## How MCD runs it

- **Headless streaming:** `agy -p <prompt> --output-format stream-json --sandbox`
- **Read mode (`read` or `output_only`):** `--mode plan`
- **Edit mode (`edit`):** `--mode accept-edits` (`--dangerously-skip-permissions` is never used)
- **Model & session resume:** `--model <model>`, `--resume <conversation_id>`, and `--print-timeout <seconds>s`
- Verified live against `agy` `1.5.20` on macOS (`init`, `step_update`, and `result` JSONL frames with token usage).
