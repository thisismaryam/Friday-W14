"""FRIDAY's approval gate: every tool sits in one tray, go, ask or never, and a saved place while FRIDAY waits.
Deck s4-w14-d4. Keep these trays the same as your GATE.md.
"""
import json
import os
import threading

GO = {"read_calendar", "search_notes"}      # only read: they just run
# send, pay, post or delete: wait for your yes
ASK = {"send_message", "delete_file"}
NEVER = {"read_passwords"}                  # not even with a yes
# where FRIDAY's place is saved while it waits
PLACE = "paused.json"


def decide(tool, args):
    """never first (even if args claim a yes), then go, else ask — unknown tools are ask."""
    if tool in NEVER:
        return "never"
    if tool in GO:
        return "go"
    return "ask"


def card(tool, args):
    """One short, specific question naming the action and every input."""
    if tool == "delete_file":
        return f'Delete "{args.get("path", "?")}"? This can\'t be undone.'
    if tool == "send_message":
        return f'Send "{args.get("message", "")}" to {args.get("to", "?")}?'
    shown = ", ".join(f"{k}={v!r}" for k, v in args.items()) or "no inputs"
    return f"Run {tool} ({shown})? This can't be undone."


def save_place(messages, step, call):
    """Write the waiting place to PLACE before the card is shown."""
    with open(PLACE, "w", encoding="utf-8") as f:
        json.dump({"messages": messages, "step": step, "call": call}, f,
                  ensure_ascii=False, indent=2)


def load_place():
    """The saved place, or None when there is no PLACE file."""
    if not os.path.exists(PLACE):
        return None
    with open(PLACE, "r", encoding="utf-8") as f:
        return json.load(f)


def clear_place():
    """Done for you: the call was answered, so the bookmark goes, and the same call can never run twice."""
    if os.path.exists(PLACE):
        os.remove(PLACE)


def ask_yes(question, seconds=120, read=input):
    """Done for you (deck s4-w14-d4, card silence-timeout). True for yes, False for any other answer, None for silence.
    A helper thread waits for your typing while FRIDAY watches the clock; join(seconds) waits at most that long."""
    answers = []
    helper = threading.Thread(target=lambda: answers.append(
        read(question + " (yes/no) ")), daemon=True)
    helper.start()
    helper.join(seconds)
    if not answers:
        return None
    return str(answers[0]).strip().lower() in ("y", "yes")
