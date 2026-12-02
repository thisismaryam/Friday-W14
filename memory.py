"""FRIDAY's long-term memory: three drawers (event, fact, habit) in one JSON file, as plain functions, no class.
When FRIDAY starts again and imports memory.py, load() finds what the last run saved. Deck s4-w14-d3.

Each card is a dict: {"kind": "fact", "key": "sister", "value": "Maya", "expires": None or a time.time() number}.
Fill in the TODOs one at a time and run python -m pytest after each: a red test names the TODO it waits for.
"""
import json
import os
import re
import time

PATH = "memory.json"   # the one place the file's name lives
CAP = 50               # cards per drawer
DAY = 86400            # seconds in a day
KINDS = ("event", "fact", "habit")


def load():
    """Every card saved so far, or [] on the very first run."""
    if not os.path.exists(PATH):
        return []
    with open(PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save(cards):
    """Write every card to PATH."""
    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=2)


def remember(kind, key, value, ttl_days=None):
    """Files one card. Events are added; a fact or habit replaces the card with the same key (any case)."""
    if kind not in KINDS:
        raise ValueError(f"kind must be one of {KINDS}, not {kind!r}")
    cards = load()
    if kind in ("fact", "habit"):
        cards = [c for c in cards if not (c["kind"] == kind and c["key"].lower() == key.lower())]
    expires = time.time() + ttl_days * DAY if ttl_days is not None else None
    cards.append({"kind": kind, "key": key, "value": value, "expires": expires})
    save(cards)


def correct(key, value):
    """You said: that's wrong. The fact with this key (any case) gets the new value, no copy of the old is kept."""
    cards = load()
    for c in cards:
        if c["kind"] == "fact" and c["key"].lower() == key.lower():
            c["value"] = value
    save(cards)


def forget():
    """Drop cards whose time is up, then keep only the newest CAP cards in each drawer."""
    now = time.time()
    cards = [c for c in load() if c.get("expires") is None or c["expires"] > now]
    kept = []
    for kind in KINDS:
        drawer = [c for c in cards if c["kind"] == kind]
        kept.extend(drawer[-CAP:])
    save(kept)


def words(text):
    """Done for you: the lower-case words in a text."""
    return set(re.findall(r"[a-z0-9]+", str(text).lower()))


def brief(question):
    """The morning brief: every habit, plus only the events and facts that share a word with the question."""
    q = words(question)
    lines = []
    for c in load():
        if c["kind"] == "habit" or (q & words(c["key"]) ) or (q & words(c["value"])):
            lines.append(f"{c['kind']}: {c['key']} = {c['value']}")
    return "\n".join(lines)