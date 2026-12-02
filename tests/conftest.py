"""Shared test helpers. pytest loads this file by itself, before the tests (deck s4-w14-d5, card script-model).

Script is a pretend model: it hands out the replies you give it, in order, so a test knows exactly what the model
will do, with no network and no key. The fixture `desk` runs each test in a fresh folder, so memory.json and
paused.json never touch your real ones.
"""
import pytest


class Script:
    def __init__(self, replies):
        self.replies, self.calls = list(replies), 0

    def __call__(self, messages):
        self.calls += 1
        assert self.replies, "the model was called again after a reply that should have ended the loop"
        return self.replies.pop(0)


def use(tool, **inp):
    return {"stop_reason": "tool_use", "tool": tool, "input": inp}


def done(text):
    return {"stop_reason": "end_turn", "text": text}


@pytest.fixture
def desk(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path
