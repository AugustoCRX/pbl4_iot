from utils.dispatcher import dispatcher, read_state, write_state, derive_motion_state


async def handle_brake(amount: int, log_dir: str = "log/events"):
    state = read_state()
    state["acceleration"] = -abs(amount)
    state["motion_state"] = derive_motion_state(state["speed"], state["acceleration"])
    write_state(state)

    accel_str = f"ACELERATION - {amount} KM/H PER SECOND"
    log_lines = ["VEICULO A", f"SPEED: {state['speed']} KM/H", accel_str]

    await dispatcher.dispatch(
        "speed",
        f"{log_dir}/speed.log",
        log_lines,
        state,
        notify_vb=True,
    )
    return state
