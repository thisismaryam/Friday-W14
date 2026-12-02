# FRIDAY, week 14: a clean desk, a memory, and a pause

FRIDAY remembers me between chats, forgets on purpose, and asks before anything it can't take back.

(Rewrite these lines in your own words, and write `MEMORY.md`, `GATE.md` and the diagram yourself: they are yours alone. Keep the trays in `gate.py` the same as `GATE.md`.)

## What is in this starter

- `memory.py`: three drawers in one JSON file (`memory.json`), as plain functions, so a restart finds what the last run saved.
- `gate.py`: go, ask and never; the approval card; FRIDAY's saved place (`paused.json`); and `ask_yes`, a question with a time limit, so silence means no.
- `loop.py`: the week 13 loop with the gate in it, and `resume()` to carry on after a restart. Put the same gate into your own week 13 `agent.py`.
- `tests/`: ready tests with a pretend model (`tests/conftest.py`), so they need no network and no key.

Every TODO names the card that teaches it.

## Fill it in

```
python -m pip install -r requirements.txt
python -m pytest
```

On a Mac or Linux, type `python3` if `python` is not found. Fill in TODO 1, run the tests, then TODO 2, and so on.

## Plug it into your week 13 FRIDAY

Copy `memory.py`, `gate.py` and your week 13 files into the same repo. Then (deck s4-w14-d3, card brief-in):

```python
import memory

question = "What should I get my sister?"
task = "What you remember about me:\n" + memory.brief(question) + "\n\n" + question
```

Give the model a `remember` tool with a schema, the way `tools.SCHEMAS` describes the week 13 tools, and add
`"remember": lambda kind, key, value: memory.remember(kind, key, value) or "Saved."` to the tools `run_agent` runs.
Every tool the model may call needs a schema (`delete_file` too), and a tray in `gate.py` and `GATE.md`.

## How a pause works

1. FRIDAY picks an ask tool. The gate saves its place in `paused.json`, then shows the card.
2. You type yes: it runs, the saved place is cleared, and FRIDAY carries on.
3. You type anything else: it does not run, and the model is told you said no.
4. You say nothing before the time is up: it does not run, and FRIDAY stops with its place saved. Start FRIDAY again and call `resume()` first: it shows the card again and carries on from the saved step.
