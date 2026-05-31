from __future__ import annotations

import cv2
import mediapipe as mp

from hand_tracker.config import TrackingConfig
from hand_tracker.landmarks import HandLandmarks, Point


class HandTracker:
    def __init__(self, config: TrackingConfig) -> None:
        from mediapipe.tasks.python import BaseOptions
        from mediapipe.tasks.python import vision

        options = vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=config.resolved_model_path),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=config.max_num_hands,
            min_hand_detection_confidence=config.min_detection_confidence,
            min_hand_presence_confidence=config.min_hand_presence_confidence,
            min_tracking_confidence=config.min_tracking_confidence,
        )
        self._landmarker = vision.HandLandmarker.create_from_options(options)
        self._timestamp_ms = 0

    def __enter__(self) -> "HandTracker":
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()

    def detect(self, frame_bgr) -> tuple[list[HandLandmarks], object]:
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        self._timestamp_ms += 33
        result = self._landmarker.detect_for_video(image, self._timestamp_ms)

        hands: list[HandLandmarks] = []
        if not result.hand_landmarks:
            return hands, result

        handedness_labels: list[str | None] = []
        if result.handedness:
            handedness_labels = [
                handedness[0].category_name if handedness else None
                for handedness in result.handedness
            ]

        for index, hand_landmarks in enumerate(result.hand_landmarks):
            label = handedness_labels[index] if index < len(handedness_labels) else None
            points = tuple(
                Point(landmark.x, landmark.y, landmark.z)
                for landmark in hand_landmarks
            )
            hands.append(HandLandmarks(points=points, handedness=label))

        return hands, result

    def close(self) -> None:
        self._landmarker.close()
