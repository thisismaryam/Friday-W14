"""FRIDAY's week 13 loop with the gate in it, and a way to carry on after a restart.

Replies are in the course shape: {"stop_reason": "tool_use", "tool": ..., "input": {...}} or {"stop_reason":
"end_turn", "text": ...}. Your own week 13 agent.py works the same way: put the gate in it the way TODO 9 says.
"""
import gate


def run_tool(tools, call):
    """Done for you (lab-s4v2-agent-loop)."""
    fn = tools.get(call["tool"])
    if fn is None:
        return "unknown tool: " + str(call["tool"])
    return str(fn(**(call.get("input") or {})))


def run_agent(model, tools, task, max_steps=20, ask=gate.ask_yes, messages=None, step=0):
    """Runs the loop. Returns {"answer", "stop_reason", "steps"}. messages and step let a resumed run carry on."""
    messages = list(messages) if messages else [
        {"role": "user", "content": task}]
    steps = step
    while steps < max_steps:
        reply = model(messages)
        steps = steps + 1
        if reply["stop_reason"] != "tool_use":
            answer = reply.get(
                "text") if reply["stop_reason"] == "end_turn" else None
            return {"answer": answer, "stop_reason": reply["stop_reason"], "steps": steps}
        call = {"tool": reply["tool"], "input": reply.get("input") or {}}
        messages.append(
            {"role": "assistant", "tool": call["tool"], "input": call["input"]})

        decision = gate.decide(call["tool"], call["input"])
        if decision == "never":
            messages.append({"role": "tool",
                             "content": "Not allowed: " + str(call["tool"]) + " is never run."})
            continue
        if decision == "ask":
            # save BEFORE the card
            gate.save_place(messages, steps, call)
            answer = ask(gate.card(call["tool"], call["input"]))
            if answer is True:
                result = run_tool(tools, call)
                gate.clear_place()
                messages.append({"role": "tool", "content": result})
                continue
            if answer is False:
                gate.clear_place()
                messages.append(
                    {"role": "tool", "content": "You said no, so I did not do it."})
                continue
            # silence
            return {"answer": None, "stop_reason": "waiting_for_you", "steps": steps}
        # decision == "go": only reads, just run it
        messages.append({"role": "tool", "content": run_tool(tools, call)})
    return {"answer": None, "stop_reason": "max_steps", "steps": steps}


def resume(model, tools, max_steps=20, ask=gate.ask_yes):
    """After a restart: finish the waiting call, then carry on from the saved step. None when nothing is waiting."""
    place = gate.load_place()
    if place is None:
        return None
    call = place["call"]
    answer = ask(gate.card(call["tool"], call["input"]))
    if answer is None:
        return {"answer": None, "stop_reason": "waiting_for_you", "steps": place["step"]}
    if answer is True:
        result = run_tool(tools, call)
    else:
        result = "You said no, so I did not do it."
    messages = list(place["messages"])
    messages.append({"role": "tool", "content": result})
    gate.clear_place()
    return run_agent(model, tools, None, max_steps, ask, messages, place["step"])
