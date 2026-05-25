from utils.dispatcher import dispatcher, read_state, write_state, derive_motion_state


async def handle_accelerate(acceleration: int, log_dir: str = "log/events"):
    state = read_state()
    state["acceleration"] = acceleration
    state["motion_state"] = derive_motion_state(state["speed"], acceleration)
    write_state(state)

    accel_str = f"ACELERATION: {acceleration} KM/H PER SECOND"
    log_lines = ["VEICULO A", accel_str]

    await dispatcher.dispatch(
        "speed",
        f"{log_dir}/speed.log",
        log_lines,
        state,
        notify_vb=False,
    )
    return state
