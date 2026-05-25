from utils.dispatcher import dispatcher, read_state, write_state


async def handle_object_detection(
    state_flag: bool, distance: int = 0, log_dir: str = "log/events"
):
    state = read_state()
    state["object_detection"]["state"] = state_flag
    write_state(state)

    if state_flag:
        log_lines = ["VEICULO A", f"OBJECTED DETECTED IN {distance:06d} METERS"]
    else:
        log_lines = ["VEICULO A", "OBJECT DETECTION CLEARED"]

    await dispatcher.dispatch(
        "object_detection",
        f"{log_dir}/object_detection.log",
        log_lines,
        state,
        notify_vb=True,
    )
    return state
