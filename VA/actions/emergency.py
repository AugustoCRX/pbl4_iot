from utils.dispatcher import dispatcher, read_state, write_state


async def handle_emergency(
    state_flag: bool, stop: bool, severity: str, log_dir: str = "log/events"
):
    state = read_state()
    prev_emergency = state["emergency"]["state"]
    state["emergency"]["state"] = state_flag
    state["emergency"]["stop"] = stop
    state["emergency"]["severity"] = severity
    write_state(state)

    if state_flag and not prev_emergency:
        log_lines = ["VEICULO A", "EMERGENCY DETECTED"]
    elif not state_flag and prev_emergency:
        log_lines = ["VEICULO A", "EMERGENCY DISSIPATE"]
    elif state_flag and stop:
        log_lines = ["VEICULO A", "EMERGENCY STOP DETECTED"]
    else:
        log_lines = ["VEICULO A", f"EMERGENCY STATE: {state_flag}"]

    await dispatcher.dispatch(
        "emergency",
        f"{log_dir}/emergency.log",
        log_lines,
        state,
        notify_vb=True,
    )
    return state
