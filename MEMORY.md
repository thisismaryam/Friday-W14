# MEMORY.md — what BARBIE remembers, and how it forgets

Three drawers (events, facts, habits) in one file, `memory.json`, driven by plain functions in `memory.py`.

## events
- Stored: things that happened at a time — plans, appointments, "dentist Tuesday 9:00".
- Fetched: in the morning brief only when the question shares a word with the event's key or value.
- Forgotten: on a time to live. `remember(..., ttl_days=N)` sets `expires = now + N*DAY`; `forget()` drops the card once that time passes. Events with no ttl are kept until the per-drawer cap trims them.

## facts
- Stored: durable truths about me — "sister = Maya", "home = Bristol". One card per key, any case.
- Fetched: in the brief when the question matches a word; and via the `remember` tool when the model saves something new.
- Forgotten: a correction replaces the old value on disk (`correct()`), and the per-drawer cap keeps only the newest `CAP = 50`.

## habits
- Stored: how I like things — "answers = short".
- Fetched: every habit goes into every morning brief, no question needed.
- Forgotten: replaced by key like facts, or trimmed by the per-drawer cap.

## Size cap
The brief stays small on purpose: all habits, plus only the events and facts that share a word with the question. I keep it under roughly 2 KB / 30 lines; anything past that means the question is too broad, not that the brief should grow.