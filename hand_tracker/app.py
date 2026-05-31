from __future__ import annotations

import cv2
import logging
from time import monotonic

from hand_tracker.camera import Camera
from hand_tracker.config import AppConfig
from hand_tracker.controller import ComputerController
from hand_tracker.gestures import GestureRecognizer, GestureType
from hand_tracker.overlay import OverlayRenderer
from hand_tracker.tracker import HandTracker


class HandControlApp:
    def __init__(self, config: AppConfig) -> None:
        self._config = config
        self._paused = config.start_paused
        self._last_pause_toggle_at = 0.0
        self._pause_gesture_frames = 0
        self._logger = logging.getLogger(__name__)

    def run(self) -> int:
        recognizer = GestureRecognizer(self._config.control)
        controller = ComputerController(self._config.control)
        overlay = OverlayRenderer(self._config)

        try:
            with Camera(self._config.camera) as camera, HandTracker(self._config.tracking) as tracker:
                while True:
                    frame = camera.read()
                    if frame is None:
                        continue

                    hands, tracking_result = tracker.detect(frame.image)
                    gesture = recognizer.recognize_hands(hands)

                    if self._should_toggle_pause(gesture):
                        self._paused = not self._paused
                        self._logger.info("Hand control paused=%s", self._paused)
                        controller.reset_motion()
                    elif self._paused:
                        controller.reset_motion()
                    else:
                        controller.apply(gesture)

                    overlay.draw(frame.image, tracking_result, gesture, self._paused)
                    cv2.imshow(self._config.window_name, frame.image)

                    key = cv2.waitKey(1) & 0xFF
                    if key in (ord("q"), 27):
                        break
                    if key == ord("p"):
                        self._paused = not self._paused
                        self._logger.info("Hand control paused=%s", self._paused)
                        controller.reset_motion()
        finally:
            controller.reset_motion()
            cv2.destroyAllWindows()

        return 0

    def _should_toggle_pause(self, gesture) -> bool:
        if gesture.type is not GestureType.PAUSE_TOGGLE:
            self._pause_gesture_frames = 0
            return False

        self._pause_gesture_frames += 1
        if self._pause_gesture_frames < self._config.control.action_hold_frames:
            return False

        now = monotonic()
        if now - self._last_pause_toggle_at < self._config.control.utility_cooldown_seconds * 2:
            return False

        self._last_pause_toggle_at = now
        self._pause_gesture_frames = 0
        return True
