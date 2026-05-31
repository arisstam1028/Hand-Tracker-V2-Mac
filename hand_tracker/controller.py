from __future__ import annotations

from time import monotonic

from hand_tracker.config import ControlConfig
from hand_tracker.gestures import Gesture, GestureType
from hand_tracker.smoothing import ExponentialSmoother


class ComputerController:
    def __init__(self, config: ControlConfig) -> None:
        import pyautogui

        self._pyautogui = pyautogui
        self._config = config
        self._smoother = ExponentialSmoother(config.movement_smoothing)
        self._last_click_at = 0.0
        self._last_scroll_at = 0.0
        self._last_utility_at = 0.0
        self._last_switch_at = 0.0
        self._last_gesture: GestureType = GestureType.NONE
        self._consecutive_frames = 0
        self._left_pinch_frames = 0
        self._dragging = False
        self._screen_width, self._screen_height = pyautogui.size()
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0

    def apply(self, gesture: Gesture) -> None:
        if gesture.type is not GestureType.LEFT_PINCH:
            self._finish_left_pinch()

        if gesture.type is GestureType.NONE:
            self._last_gesture = GestureType.NONE
            self._consecutive_frames = 0
            return

        if gesture.type is self._last_gesture:
            self._consecutive_frames += 1
        else:
            self._last_gesture = gesture.type
            self._consecutive_frames = 1

        if gesture.cursor_x is not None and gesture.cursor_y is not None:
            self._move_cursor(gesture.cursor_x, gesture.cursor_y)

        if gesture.type is GestureType.LEFT_PINCH:
            self._handle_left_pinch()
            return

        if self._consecutive_frames < self._config.action_hold_frames:
            return

        if gesture.type is GestureType.MOVE:
            return
        elif gesture.type is GestureType.RIGHT_CLICK:
            if self._consecutive_frames == self._config.action_hold_frames:
                self._click("right")
        elif gesture.type is GestureType.DOUBLE_CLICK:
            if self._consecutive_frames == self._config.action_hold_frames:
                self._double_click()
        elif gesture.type is GestureType.TAB_LEFT:
            self._repeat_switch_hotkey("ctrl", "shift", "tab")
        elif gesture.type is GestureType.TAB_RIGHT:
            self._repeat_switch_hotkey("ctrl", "tab")
        elif gesture.type is GestureType.APP_LEFT:
            self._repeat_switch_hotkey("alt", "shift", "tab")
        elif gesture.type is GestureType.APP_RIGHT:
            self._repeat_switch_hotkey("alt", "tab")
        elif gesture.type is GestureType.APP_PLAY_PAUSE:
            if self._consecutive_frames == self._config.action_hold_frames:
                self._press_utility_key("playpause")
        elif gesture.type is GestureType.FULLSCREEN_TOGGLE:
            if self._consecutive_frames == self._config.action_hold_frames:
                self._press_utility_key("f")
        elif gesture.type is GestureType.ZOOM_IN:
            self._repeat_switch_hotkey("ctrl", "+")
        elif gesture.type is GestureType.ZOOM_OUT:
            self._repeat_switch_hotkey("ctrl", "-")
        elif gesture.type is GestureType.SHOW_DESKTOP:
            if self._consecutive_frames == self._config.action_hold_frames:
                self._hotkey_utility("win", "d")
        elif gesture.type is GestureType.SCREENSHOT:
            if self._consecutive_frames == self._config.action_hold_frames:
                self._hotkey_utility("win", "prtscr")
        elif gesture.type is GestureType.SCROLL_UP:
            self._scroll(self._config.scroll_amount)
        elif gesture.type is GestureType.SCROLL_DOWN:
            self._scroll(-self._config.scroll_amount)
        elif gesture.type is GestureType.VOLUME_UP:
            self._press_utility_key("volumeup")
        elif gesture.type is GestureType.VOLUME_DOWN:
            self._press_utility_key("volumedown")

    def reset_motion(self) -> None:
        self._finish_left_pinch(click_if_short=False)
        self._smoother.reset()
        self._last_gesture = GestureType.NONE
        self._consecutive_frames = 0
        self._left_pinch_frames = 0

    def _move_cursor(self, normalized_x: float, normalized_y: float) -> None:
        margin = self._config.active_margin
        x = self._normalize_active_area(normalized_x, margin)
        y = self._normalize_active_area(normalized_y, margin)
        target_x = x * (self._screen_width - 1)
        target_y = y * (self._screen_height - 1)
        point = self._smoother.update(target_x, target_y)
        self._pyautogui.moveTo(point.x, point.y)

    def _click(self, button: str) -> None:
        now = monotonic()
        if now - self._last_click_at < self._config.click_cooldown_seconds:
            return
        self._pyautogui.click(button=button)
        self._last_click_at = now

    def _double_click(self) -> None:
        now = monotonic()
        if now - self._last_click_at < self._config.click_cooldown_seconds:
            return
        self._pyautogui.doubleClick()
        self._last_click_at = now

    def _handle_left_pinch(self) -> None:
        self._left_pinch_frames += 1
        if self._dragging:
            return
        if self._left_pinch_frames >= self._config.drag_start_frames:
            self._pyautogui.mouseDown(button="left")
            self._dragging = True

    def _finish_left_pinch(self, click_if_short: bool = True) -> None:
        if self._dragging:
            self._pyautogui.mouseUp(button="left")
        elif click_if_short and self._left_pinch_frames >= self._config.action_hold_frames:
            self._click("left")

        self._dragging = False
        self._left_pinch_frames = 0

    def _scroll(self, amount: int) -> None:
        now = monotonic()
        if now - self._last_scroll_at < self._config.scroll_cooldown_seconds:
            return
        self._pyautogui.scroll(amount)
        self._last_scroll_at = now

    def _press_utility_key(self, key: str) -> None:
        now = monotonic()
        if now - self._last_utility_at < self._config.utility_cooldown_seconds:
            return
        self._pyautogui.press(key)
        self._last_utility_at = now

    def _hotkey_utility(self, *keys: str) -> None:
        now = monotonic()
        if now - self._last_utility_at < self._config.utility_cooldown_seconds:
            return
        self._pyautogui.hotkey(*keys)
        self._last_utility_at = now

    def _repeat_switch_hotkey(self, *keys: str) -> None:
        now = monotonic()
        if now - self._last_switch_at < self._config.switch_repeat_seconds:
            return
        self._pyautogui.hotkey(*keys)
        self._last_switch_at = now

    @staticmethod
    def _normalize_active_area(value: float, margin: float) -> float:
        scaled = (value - margin) / (1 - margin * 2)
        return min(1.0, max(0.0, scaled))
