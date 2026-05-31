from __future__ import annotations

from dataclasses import dataclass

import cv2

from hand_tracker.config import CameraConfig


@dataclass(frozen=True)
class Frame:
    image: object
    width: int
    height: int


class Camera:
    def __init__(self, config: CameraConfig) -> None:
        self._config = config
        self._capture: cv2.VideoCapture | None = None

    def __enter__(self) -> "Camera":
        self.open()
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.release()

    def open(self) -> None:
        capture = cv2.VideoCapture(self._config.index, cv2.CAP_DSHOW)
        capture.set(cv2.CAP_PROP_FRAME_WIDTH, self._config.width)
        capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self._config.height)
        capture.set(cv2.CAP_PROP_FPS, self._config.fps)

        if not capture.isOpened():
            raise RuntimeError(f"Could not open camera index {self._config.index}.")

        self._capture = capture

    def read(self) -> Frame | None:
        if self._capture is None:
            raise RuntimeError("Camera is not open.")

        ok, image = self._capture.read()
        if not ok:
            return None

        if self._config.mirror:
            image = cv2.flip(image, 1)

        height, width = image.shape[:2]
        return Frame(image=image, width=width, height=height)

    def release(self) -> None:
        if self._capture is not None:
            self._capture.release()
            self._capture = None
