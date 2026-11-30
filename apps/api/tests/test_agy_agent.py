"""Antigravity CLI (agy) adapter: verified stream-json parsing, sandboxed argv, and tool catalog pin."""
import json
from pathlib import Path
from types import SimpleNamespace

import agents
import tool_install


def test_build_agy_read_and_edit_modes():
    read_card = SimpleNamespace(mode="read", output_only=False, timeout_s=300)
    argv_read = agents.build_agy(read_card, "Check files", "gemini-3.1-pro-preview", 5.0, "/usr/local/bin/agy")
    assert argv_read[:6] == ["/usr/local/bin/agy", "-p", "Check files", "--output-format", "stream-json", "--mode"]
    assert "plan" in argv_read
    assert "--sandbox" in argv_read
    assert "--dangerously-skip-permissions" not in argv_read
    assert "--disable-slash-commands" not in argv_read
    assert "--model" in argv_read and "gemini-3.1-pro-preview" in argv_read
    assert "--print-timeout" in argv_read and "300s" in argv_read

    edit_card = SimpleNamespace(mode="edit", output_only=False, timeout_s=600)
    argv_edit = agents.build_agy(edit_card, "Fix bug", None, 0.0, "/usr/local/bin/agy", session_id="conv-123")
    assert "accept-edits" in argv_edit
    assert "--sandbox" in argv_edit
    assert "--resume" in argv_edit and "conv-123" in argv_edit


def test_agy_parser_reads_live_stream_json_shape():
    parser = agents.AgyParser()
    lines = [
        json.dumps({"event": "init", "conversation_id": "15c12bbc-f804-4934-9926-92a48f5a02f5",
                    "init": {"cwd": "/tmp", "permission_mode": "request-review"}}),
        json.dumps({"event": "step_update", "step_update": {"step_index": 1, "state": "ACTIVE",
                    "step_type": "agent_response", "text_delta": "OK"}}),
        json.dumps({"event": "result", "result": {"conversation_id": "15c12bbc-f804-4934-9926-92a48f5a02f5",
                    "status": "SUCCESS", "response": "OK\n", "num_turns": 1,
                    "usage": {"input_tokens": 9254, "output_tokens": 19, "cache_read_tokens": 0}}}),
    ]
    out = [msg for line in lines for msg in parser.feed(line)]
    assert any("started:" in m for m in out)
    assert "OK" in out
    assert parser.meta.provider == "google"
    assert parser.meta.session_id == "15c12bbc-f804-4934-9926-92a48f5a02f5"
    assert parser.meta.input_tokens == 9254
    assert parser.meta.output_tokens == 19
    assert parser.meta.cached_input_tokens == 0
    assert parser.meta.result_text == "OK"
    assert parser.meta.error is None


def test_agy_parser_reports_errors():
    parser = agents.AgyParser()
    out = parser.feed(json.dumps({"event": "result", "result": {"status": "ERROR", "error": "quota exceeded"}}))
    assert parser.meta.error == "quota exceeded"
    assert any("quota exceeded" in m for m in out)


def test_agy_registered_and_pinned_in_tool_catalog():
    assert "agy" in agents.REGISTRY
    assert "agy" in agents.SUBSCRIPTION_AGENTS
    assert "agy" in agents.BILLED_AGENTS
    catalog = tool_install.load_catalog(Path(agents.__file__).parent)
    assert "agy" in catalog.raw["tools"]
    agy = catalog.raw["tools"]["agy"]
    assert agy["version"] == "1.5.20"
    assert set(agy["archive"]) >= {"darwin-arm64", "linux-arm64"}
