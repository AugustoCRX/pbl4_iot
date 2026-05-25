from utils.dispatcher import dispatcher, read_state, write_state


async def handle_turn(direction: str, log_dir: str = "log/events"):
    state = read_state()
    state["turn"]["direction"] = direction
    write_state(state)

    log_lines = ["VEICULO A", f"TURN {direction.upper()}"]

    await dispatcher.dispatch(
        "turn",
        f"{log_dir}/turn.log",
        log_lines,
        state,
        notify_vb=True,
    )
    return state
