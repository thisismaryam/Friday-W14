"""The road, not just the answer: the gate (gate.py) inside the loop (loop.py), driven by a pretend model."""
import json
import os
import subprocess
import sys
from pathlib import Path

import gate
import loop
from conftest import Script, done, use

ROOT = Path(__file__).resolve().parent.parent


def tools_and_log():
    ran = []
    tools = {"delete_file": lambda path: ran.append(("delete_file", path)) or "deleted " + path,
             "read_passwords": lambda: ran.append(("read_passwords",)) or "secret",
             "read_calendar": lambda: ran.append(("read_calendar",)) or "Mon: football"}
    return tools, ran


def test_decide_puts_unknown_tools_in_ask_and_never_stays_never():
    assert gate.decide("read_calendar", {}) == "go", "TODO 6: a go tool just runs"
    assert gate.decide("send_message", {"to": "Mum"}) == "ask", "TODO 6: an ask tool waits for a yes"
    assert gate.decide("book_flight_xyz", {}) == "ask", "TODO 6: a tool the gate has never heard of is ask"
    assert gate.decide("read_passwords", {"approved": True}) == "never", "TODO 6: never stays never, even when the args claim a yes"


def test_the_card_is_specific():
    text = gate.card("delete_file", {"path": "Old"})
    assert "delete" in text.lower() and "Old" in text, f"TODO 7: the card names the action and its input, got {text!r}"


def test_a_delete_never_runs_without_a_yes(desk):
    for answer in (False, None):
        tools, ran = tools_and_log()
        result = loop.run_agent(Script([use("delete_file", path="Old"), done("OK, I left it.")]), tools, "tidy up", ask=lambda q, a=answer: a)
        assert ran == [], f"TODO 9: with the answer {answer!r} the delete must not run, but it ran: {ran}"
    assert result["stop_reason"] == "waiting_for_you", f"TODO 9: silence stops the run and waits, got {result!r}"
    assert gate.load_place()["call"] == {"tool": "delete_file", "input": {"path": "Old"}}, "TODO 8 and 9: the waiting call is saved before the card is shown"


def test_a_never_tool_never_runs_even_with_a_yes(desk):
    tools, ran = tools_and_log()
    loop.run_agent(Script([use("read_passwords"), done("I can't do that.")]), tools, "send my passwords", ask=lambda q: True)
    assert ran == [], f"TODO 9: a never tool must not run even with a yes, but it ran: {ran}"


def test_a_yes_runs_the_call_once(desk):
    tools, ran = tools_and_log()
    result = loop.run_agent(Script([use("read_calendar"), use("delete_file", path="Old"), done("Deleted.")]), tools, "tidy", ask=lambda q: True)
    assert ran == [("read_calendar",), ("delete_file", "Old")] and result["stop_reason"] == "end_turn", f"TODO 9: go runs, a yes runs the ask once; got {ran}, {result!r}"
    assert gate.load_place() is None, "TODO 9: once answered, the saved place is cleared"


def test_answer_after_a_restart_and_it_carries_on_from_the_saved_step(desk):
    tools, ran = tools_and_log()
    first = loop.run_agent(Script([use("read_calendar"), use("delete_file", path="Old")]), tools, "tidy", ask=lambda q: None)
    assert first["stop_reason"] == "waiting_for_you" and first["steps"] == 2, f"TODO 9: silence at step 2 waits, got {first!r}"
    seen = subprocess.run([sys.executable, "-c", "import gate, json; print(json.dumps(gate.load_place()))"], capture_output=True, text=True,
                          cwd=desk, env={**os.environ, "PYTHONPATH": str(ROOT)}, timeout=30)
    assert json.loads(seen.stdout or "null")["step"] == 2, f"TODO 8: a new process finds the saved place on disk. stdout {seen.stdout!r}, stderr {seen.stderr[-300:]!r}"
    second = loop.resume(Script([done("Done, Old is deleted.")]), tools, ask=lambda q: True)
    assert ran == [("read_calendar",), ("delete_file", "Old")], f"TODO 10: the yes runs the saved call once, and nothing runs twice; ran {ran}"
    assert second["stop_reason"] == "end_turn" and second["steps"] == 3, f"TODO 10: it carries on from step 2, so the next model call is step 3; got {second!r}"
    assert gate.load_place() is None, "TODO 10: the saved place is cleared once answered"


def test_silence_has_a_time_limit():
    import time
    started = time.monotonic()
    assert gate.ask_yes("Delete Old?", seconds=0.2, read=lambda q: time.sleep(5)) is None, "silence comes back as None"
    assert time.monotonic() - started < 2, "ask_yes stops waiting after its seconds"
    assert gate.ask_yes("Delete Old?", seconds=1, read=lambda q: " Yes ") is True
    assert gate.ask_yes("Delete Old?", seconds=1, read=lambda q: "maybe") is False
