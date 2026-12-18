import logging
import screeninfo

logger = logging.getLogger(__name__)

def guess_projector_monitor() -> int:
    for i, monitor in enumerate(screeninfo.get_monitors()):
        if not monitor.is_primary:
            return i
    
    raise RuntimeError("Could not find a suitable monitor for projection")


def projector_monitor(projector_id: int | None = None) -> screeninfo.Monitor:
    if projector_id is None:
        projector_id = guess_projector_monitor()

    monitor = screeninfo.get_monitors()[projector_id]
    logger.info(f"Using projector {projector_id}: {monitor}")
    return monitor
    

def offset_string(m: screeninfo.Monitor) -> str:
    return f"{m.width}x{m.height}+{m.x}+-{m.y}"
