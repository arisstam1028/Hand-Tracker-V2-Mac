from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from math import hypot


class HandPoint(IntEnum):
    WRIST = 0
    THUMB_CMC = 1
    THUMB_MCP = 2
    THUMB_IP = 3
    THUMB_TIP = 4
    INDEX_MCP = 5
    INDEX_PIP = 6
    INDEX_DIP = 7
    INDEX_TIP = 8
    MIDDLE_MCP = 9
    MIDDLE_PIP = 10
    MIDDLE_DIP = 11
    MIDDLE_TIP = 12
    RING_MCP = 13
    RING_PIP = 14
    RING_DIP = 15
    RING_TIP = 16
    PINKY_MCP = 17
    PINKY_PIP = 18
    PINKY_DIP = 19
    PINKY_TIP = 20


@dataclass(frozen=True)
class Point:
    x: float
    y: float
    z: float = 0.0

    def distance_to(self, other: "Point") -> float:
        return hypot(self.x - other.x, self.y - other.y)


@dataclass(frozen=True)
class HandLandmarks:
    points: tuple[Point, ...]
    handedness: str | None = None

    def point(self, point: HandPoint) -> Point:
        return self.points[int(point)]

    @property
    def index_tip(self) -> Point:
        return self.point(HandPoint.INDEX_TIP)

    @property
    def thumb_tip(self) -> Point:
        return self.point(HandPoint.THUMB_TIP)

    def pinch_distance(self, fingertip: HandPoint = HandPoint.INDEX_TIP) -> float:
        return self.thumb_tip.distance_to(self.point(fingertip))
