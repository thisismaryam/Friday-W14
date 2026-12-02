"""FRIDAY's memory (memory.py). Run: python -m pytest. A red test names the TODO it waits for."""
import os
import subprocess
import sys
from pathlib import Path

import memory

ROOT = Path(__file__).resolve().parent.parent


def test_a_fact_is_replaced_by_key_and_events_are_added(desk):
    memory.remember("fact", "home", "Bristol")
    memory.remember("fact", "HOME", "Leeds")
    memory.remember("event", "revision", "planned on Sunday")
    memory.remember("event", "revision", "planned on Sunday")
    cards = memory.load()
    assert [c["value"] for c in cards if c["kind"] == "fact"] == ["Leeds"], f"TODO 2: one card per fact, newest wins (any case), got {cards}"
    assert len([c for c in cards if c["kind"] == "event"]) == 2, f"TODO 2: events are added, even the same one twice, got {cards}"


def test_a_corrected_fact_replaces_the_old_value(desk):
    memory.remember("fact", "Maya birthday", "March")
    memory.correct("maya birthday", "May")
    text = (desk / memory.PATH).read_text(encoding="utf-8")
    assert "May" in text and "March" not in text, f"TODO 3: the wrong value must be gone from the file, got {text!r}"


def test_an_expired_event_is_removed_and_the_rest_stay(desk, monkeypatch):
    now = [1_800_000_000.0]
    monkeypatch.setattr(memory.time, "time", lambda: now[0])
    memory.remember("event", "dentist", "Tuesday 9:00", ttl_days=2)
    memory.remember("event", "holiday", "booked")
    now[0] += 3 * memory.DAY
    memory.forget()
    keys = [c["key"] for c in memory.load()]
    assert keys == ["holiday"], f"TODO 4: after 3 days the 2-day event is gone and the other stays, got {keys}"


def test_each_drawer_keeps_only_the_newest_cards(desk, monkeypatch):
    monkeypatch.setattr(memory, "CAP", 3)
    for i in range(5):
        memory.remember("event", f"walk {i}", "done")
    memory.forget()
    keys = [c["key"] for c in memory.load()]
    assert keys == ["walk 2", "walk 3", "walk 4"], f"TODO 4: a full drawer drops its oldest cards, got {keys}"


def test_the_brief_holds_every_habit_and_only_matching_cards(desk):
    memory.remember("habit", "answers", "short")
    memory.remember("fact", "sister", "Maya")
    memory.remember("fact", "bus", "8:05")
    text = memory.brief("What should I get my sister?")
    assert "short" in text and "Maya" in text, f"TODO 5: every habit and the sister card, got {text!r}"
    assert "8:05" not in text, f"TODO 5: the bus card does not match the question, got {text!r}"


def test_the_memory_survives_a_restart(desk):
    memory.remember("fact", "sister", "Maya")
    restart = subprocess.run([sys.executable, "-c", "import memory; print(memory.brief('my sister'))"],
                             capture_output=True, text=True, cwd=desk, env={**os.environ, "PYTHONPATH": str(ROOT)}, timeout=30)
    assert "Maya" in restart.stdout, f"TODO 1 to 5: a new process that imports memory.py again must still know Maya. stdout {restart.stdout!r}, stderr {restart.stderr[-300:]!r}"
