from __future__ import annotations

import argparse
import logging

from hand_tracker.app import HandControlApp
from hand_tracker.config import AppConfig, CameraConfig, ControlConfig, TrackingConfig
from hand_tracker.logging_setup import configure_logging


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Control a Windows computer with webcam hand gestures.")
    parser.add_argument("--camera", type=int, default=0, help="Camera index to use.")
    parser.add_argument("--width", type=int, default=1280, help="Camera capture width.")
    parser.add_argument("--height", type=int, default=720, help="Camera capture height.")
    parser.add_argument("--no-mirror", action="store_true", help="Disable mirrored camera preview.")
    parser.add_argument("--start-active", action="store_true", help="Start with computer control enabled.")
    parser.add_argument("--active-margin", type=float, default=0.12, help="Ignored edge margin for cursor mapping.")
    parser.add_argument("--pinch-threshold", type=float, default=0.48, help="Pinch distance relative to palm size.")
    return parser


def main(argv: list[str] | None = None) -> int:
    configure_logging()
    args = build_parser().parse_args(argv)
    logging.getLogger(__name__).info("Starting Hand Tracker V2")
    config = AppConfig(
        camera=CameraConfig(
            index=args.camera,
            width=args.width,
            height=args.height,
            mirror=not args.no_mirror,
        ),
        tracking=TrackingConfig(),
        control=ControlConfig(
            active_margin=args.active_margin,
            pinch_threshold=args.pinch_threshold,
        ),
        start_paused=not args.start_active,
    )
    try:
        return HandControlApp(config).run()
    except Exception:
        logging.getLogger(__name__).exception("Fatal app error")
        raise
