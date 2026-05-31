from pathlib import Path

from hand_tracker.config import TrackingConfig, writable_app_dir


def test_model_path_resolves_inside_project() -> None:
    path = Path(TrackingConfig().resolved_model_path)
    assert path.name == "hand_landmarker.task"
    assert path.parent.name == "models"


def test_writable_app_dir_is_app_specific() -> None:
    assert writable_app_dir().name == "HandTrackerV2"
