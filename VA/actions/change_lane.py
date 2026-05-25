from utils.dispatcher import dispatcher, read_state, write_state


async def handle_change_lane(state_flag: bool, direction: str, log_dir: str = "log/events"):
    state = read_state()
    state["change_lane"]["state"] = state_flag
    state["change_lane"]["direction"] = direction if state_flag else None
    write_state(state)

    log_lines = ["VEICULO A", f"CHANGE LANE {'ON' if state_flag else 'OFF'} - {direction.upper()}"]

    await dispatcher.dispatch(
        "change_lane",
        f"{log_dir}/turn.log",
        log_lines,
        state,
        notify_vb=True,
    )
    return state
