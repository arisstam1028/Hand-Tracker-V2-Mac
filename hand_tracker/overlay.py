from __future__ import annotations

import cv2

from hand_tracker.config import AppConfig
from hand_tracker.gestures import Gesture


class OverlayRenderer:
    def __init__(self, config: AppConfig) -> None:
        self._config = config

    def draw(self, image, tracking_result, gesture: Gesture, paused: bool) -> None:
        if self._config.show_landmarks and tracking_result.hand_landmarks:
            self._draw_landmarks(image, tracking_result.hand_landmarks)

        status = "PAUSED" if paused else gesture.debug_label
        cv2.rectangle(image, (12, 12), (360, 92), (20, 20, 20), -1)
        cv2.putText(image, f"Gesture: {status}", (28, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)
        cv2.putText(image, "P: pause  Q/Esc: quit", (28, 75), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (190, 220, 255), 1)

    def _draw_landmarks(self, image, hands) -> None:
        height, width = image.shape[:2]
        connections = (
            (0, 1), (1, 2), (2, 3), (3, 4),
            (0, 5), (5, 6), (6, 7), (7, 8),
            (5, 9), (9, 10), (10, 11), (11, 12),
            (9, 13), (13, 14), (14, 15), (15, 16),
            (13, 17), (17, 18), (18, 19), (19, 20),
            (0, 17),
        )

        for hand in hands:
            pixel_points = [
                (int(point.x * width), int(point.y * height))
                for point in hand
            ]
            for start, end in connections:
                cv2.line(image, pixel_points[start], pixel_points[end], (80, 220, 120), 2)
            for point in pixel_points:
                cv2.circle(image, point, 4, (40, 120, 255), -1)
