from dataclasses import dataclass
from pathlib import Path
import sys


def app_root() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent.parent


def writable_app_dir() -> Path:
    if sys.platform == "win32":
        import os

        base = Path(os.environ.get("LOCALAPPDATA", Path.home()))
        return base / "HandTrackerV2"
    return Path.home() / ".hand-tracker-v2"


@dataclass(frozen=True)
class CameraConfig:
    index: int = 0
    width: int = 1280
    height: int = 720
    fps: int = 30
    mirror: bool = True


@dataclass(frozen=True)
class TrackingConfig:
    max_num_hands: int = 2
    min_detection_confidence: float = 0.7
    min_tracking_confidence: float = 0.6
    min_hand_presence_confidence: float = 0.5
    model_path: str = "models/hand_landmarker.task"

    @property
    def resolved_model_path(self) -> str:
        path = Path(self.model_path)
        if path.is_absolute():
            return str(path)
        return str(app_root() / path)


@dataclass(frozen=True)
class ControlConfig:
    active_margin: float = 0.12
    movement_smoothing: float = 0.28
    click_cooldown_seconds: float = 0.45
    scroll_cooldown_seconds: float = 0.06
    utility_cooldown_seconds: float = 0.5
    switch_repeat_seconds: float = 0.5
    scroll_amount: int = 5
    pinch_threshold: float = 0.48
    finger_extended_ratio: float = 1.12
    scroll_deadzone: float = 0.012
    scroll_up_boundary: float = 0.42
    scroll_down_boundary: float = 0.58
    action_hold_frames: int = 3
    drag_start_frames: int = 12
    directional_left_boundary: float = 0.42
    directional_right_boundary: float = 0.58
    two_hand_close_distance: float = 0.28
    two_hand_far_distance: float = 0.58


@dataclass(frozen=True)
class AppConfig:
    camera: CameraConfig = CameraConfig()
    tracking: TrackingConfig = TrackingConfig()
    control: ControlConfig = ControlConfig()
    window_name: str = "Hand Tracker V2"
    show_landmarks: bool = True
    start_paused: bool = True
