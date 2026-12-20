"""Shared settings for the SafeCross Raspberry Pi software."""
from dataclasses import dataclass


@dataclass
class Config:
    MQTT_HOST: str = "localhost"
    MQTT_PORT: int = 1883
    PODS: tuple = ("A", "B")

    # crossing geometry and timing
    ROAD_WIDTH_M: float = 7.0
    WALK_SPEED_MS: float = 1.0          # conservative walking speed (elderly / children)
    BUFFER_S: float = 3.0
    AMBER_S: float = 3.0
    ALL_RED_S: float = 1.0
    FLASH_S: float = 2.0                # flashing-green "clearing" phase at the end of crossing
    VERIFY_TIMEOUT_S: float = 5.0
    MAX_WAIT_S: float = 45.0            # no pedestrian waits longer than this
    MIN_VEH_GREEN_S: float = 12.0       # give vehicles a minimum green between crossings

    # scheduler cost weights
    HORIZON_S: int = 40
    W_VEHICLE: float = 1.0
    W_PED: float = 0.06

    TELEMETRY_STALE_S: float = 3.0

    # vision
    PX_PER_M: float = 40.0              # calibrate: pixels per metre at the stop-line
    STOP_LINE_Y: int = 300
    CROSSWALK_ROI: tuple = (200, 320, 440, 420)   # x1, y1, x2, y2 in the camera image
    CAMERA_INDEX: int = 0
    PLATE_REGEX: str = r"^[A-Z]{2}\d{2}[A-Z]{1,3}\d{4}$"

    # topics
    T_REQUEST: str = "safecross/request"
    T_PERCEPTION: str = "safecross/perception"
    T_PHASE: str = "safecross/phase"
    T_VIOLATION: str = "safecross/violation"

    def t_tel(self, pod): return f"safecross/pod/{pod}/telemetry"
    def t_cmd(self, pod): return f"safecross/cmd/{pod}"

    @property
    def crossing_s(self):
        return self.ROAD_WIDTH_M / self.WALK_SPEED_MS + self.BUFFER_S


CFG = Config()
