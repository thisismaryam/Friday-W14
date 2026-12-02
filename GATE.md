# GATE.md — the trays, kept identical to gate.py

## go — only reads, just run
- read_calendar
- search_notes

## ask — sends, pays, posts, deletes: wait for my yes
- send_message — card: Send "<message>" to <to>?
- delete_file  — card: Delete "<path>"? This can't be undone.

## never — not even with a yes
- read_passwords

Unknown tools (not in any tray) are **ask**, never go. Silence, or any answer that is not "yes", means no.