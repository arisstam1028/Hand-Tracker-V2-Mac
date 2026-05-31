from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ScreenPoint:
    x: int
    y: int


class ExponentialSmoother:
    def __init__(self, alpha: float) -> None:
        if not 0 < alpha <= 1:
            raise ValueError("alpha must be greater than 0 and less than or equal to 1.")
        self._alpha = alpha
        self._last: tuple[float, float] | None = None

    def update(self, x: float, y: float) -> ScreenPoint:
        if self._last is None:
            smoothed = (x, y)
        else:
            previous_x, previous_y = self._last
            smoothed = (
                previous_x + self._alpha * (x - previous_x),
                previous_y + self._alpha * (y - previous_y),
            )

        self._last = smoothed
        return ScreenPoint(x=round(smoothed[0]), y=round(smoothed[1]))

    def reset(self) -> None:
        self._last = None
