from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto

from hand_tracker.config import ControlConfig
from hand_tracker.landmarks import HandLandmarks, HandPoint, Point


class GestureType(Enum):
    NONE = auto()
    MOVE = auto()
    LEFT_PINCH = auto()
    RIGHT_CLICK = auto()
    DOUBLE_CLICK = auto()
    SCROLL_UP = auto()
    SCROLL_DOWN = auto()
    VOLUME_UP = auto()
    VOLUME_DOWN = auto()
    TAB_LEFT = auto()
    TAB_RIGHT = auto()
    APP_LEFT = auto()
    APP_RIGHT = auto()
    APP_PLAY_PAUSE = auto()
    FULLSCREEN_TOGGLE = auto()
    PAUSE_TOGGLE = auto()
    ZOOM_IN = auto()
    ZOOM_OUT = auto()
    SHOW_DESKTOP = auto()
    SCREENSHOT = auto()


@dataclass(frozen=True)
class Gesture:
    type: GestureType
    cursor_x: float | None = None
    cursor_y: float | None = None
    debug_label: str = ""


@dataclass(frozen=True)
class HandPose:
    index: bool
    middle: bool
    ring: bool
    pinky: bool
    thumb: bool

    @property
    def open_palm(self) -> bool:
        return self.index and self.middle and self.ring and self.pinky

    @property
    def peace(self) -> bool:
        return self.index and self.middle and not self.ring and not self.pinky

    @property
    def index_only(self) -> bool:
        return self.index and not self.middle and not self.ring and not self.pinky

    @property
    def finger_gun(self) -> bool:
        return self.thumb and self.index and self.middle and not self.ring and not self.pinky

    @property
    def three_fingers(self) -> bool:
        return self.index and self.middle and self.ring and not self.pinky

    @property
    def pinky_only(self) -> bool:
        return not self.thumb and not self.index and not self.middle and not self.ring and self.pinky

    @property
    def rock(self) -> bool:
        return self.index and not self.middle and not self.ring and self.pinky

    @property
    def call(self) -> bool:
        return self.thumb and not self.index and not self.middle and not self.ring and self.pinky

    @property
    def thumb_only(self) -> bool:
        return self.thumb and not self.index and not self.middle and not self.ring and not self.pinky

    @property
    def fist(self) -> bool:
        return not self.index and not self.middle and not self.ring and not self.pinky


class GestureRecognizer:
    def __init__(self, config: ControlConfig) -> None:
        self._config = config
        self._previous_scroll_y: float | None = None

    def recognize(self, hand: HandLandmarks | None) -> Gesture:
        if hand is None:
            self._previous_scroll_y = None
            return Gesture(GestureType.NONE, debug_label="No hand")

        pose = self._hand_pose(hand)
        cursor = self._cursor_anchor(hand)
        index_pinch = self._pinch_ratio(hand, HandPoint.INDEX_TIP)
        middle_pinch = self._pinch_ratio(hand, HandPoint.MIDDLE_TIP)

        if index_pinch < self._config.pinch_threshold and pose.middle and pose.ring and pose.pinky:
            self._previous_scroll_y = None
            return Gesture(
                GestureType.LEFT_PINCH,
                cursor_x=cursor.x,
                cursor_y=cursor.y,
                debug_label="Left pinch / drag",
            )

        if middle_pinch < self._config.pinch_threshold and pose.index and pose.ring and pose.pinky:
            self._previous_scroll_y = None
            return Gesture(
                GestureType.RIGHT_CLICK,
                cursor_x=cursor.x,
                cursor_y=cursor.y,
                debug_label="Right click",
            )

        if pose.call:
            self._previous_scroll_y = None
            return Gesture(
                GestureType.PAUSE_TOGGLE,
                cursor_x=cursor.x,
                cursor_y=cursor.y,
                debug_label="Pause toggle",
            )

        if pose.finger_gun:
            self._previous_scroll_y = None
            return Gesture(
                GestureType.APP_PLAY_PAUSE,
                cursor_x=cursor.x,
                cursor_y=cursor.y,
                debug_label="App play/pause",
            )

        if pose.index_only:
            self._previous_scroll_y = None
            return Gesture(
                GestureType.DOUBLE_CLICK,
                cursor_x=cursor.x,
                cursor_y=cursor.y,
                debug_label="Double click",
            )

        if pose.pinky_only:
            self._previous_scroll_y = None
            return Gesture(
                GestureType.FULLSCREEN_TOGGLE,
                cursor_x=cursor.x,
                cursor_y=cursor.y,
                debug_label="Fullscreen toggle",
            )

        if pose.rock:
            self._previous_scroll_y = None
            tab = self._directional_gesture(cursor.x, GestureType.TAB_LEFT, GestureType.TAB_RIGHT)
            return Gesture(tab, cursor_x=cursor.x, cursor_y=cursor.y, debug_label=self._tab_label(tab))

        if pose.three_fingers:
            self._previous_scroll_y = None
            app = self._directional_gesture(cursor.x, GestureType.APP_LEFT, GestureType.APP_RIGHT)
            return Gesture(app, cursor_x=cursor.x, cursor_y=cursor.y, debug_label=self._app_label(app))

        if pose.thumb_only:
            self._previous_scroll_y = None
            volume = self._volume_from_thumb(hand)
            return Gesture(volume, cursor_x=cursor.x, cursor_y=cursor.y, debug_label=self._volume_label(volume))

        if pose.peace:
            scroll = self._scroll_from_peace_position(cursor.y)
            return Gesture(scroll, cursor_x=cursor.x, cursor_y=cursor.y, debug_label=self._scroll_label(scroll))

        if pose.open_palm:
            self._previous_scroll_y = None
            return Gesture(
                GestureType.MOVE,
                cursor_x=cursor.x,
                cursor_y=cursor.y,
                debug_label="Open palm move",
            )

        self._previous_scroll_y = None
        label = "Fist idle" if pose.fist else "Idle"
        return Gesture(GestureType.NONE, cursor_x=cursor.x, cursor_y=cursor.y, debug_label=label)

    def recognize_hands(self, hands: list[HandLandmarks]) -> Gesture:
        for hand in hands:
            pose = self._hand_pose(hand)
            if pose.call:
                cursor = self._cursor_anchor(hand)
                return Gesture(
                    GestureType.PAUSE_TOGGLE,
                    cursor_x=cursor.x,
                    cursor_y=cursor.y,
                    debug_label="Pause toggle",
                )

        if len(hands) >= 2:
            two_hand_gesture = self._recognize_two_hands(hands[0], hands[1])
            if two_hand_gesture.type is not GestureType.NONE:
                return two_hand_gesture

        hand = hands[0] if hands else None
        return self.recognize(hand)

    def _recognize_two_hands(self, first: HandLandmarks, second: HandLandmarks) -> Gesture:
        first_pose = self._hand_pose(first)
        second_pose = self._hand_pose(second)
        first_anchor = self._cursor_anchor(first)
        second_anchor = self._cursor_anchor(second)
        midpoint = Point(
            x=(first_anchor.x + second_anchor.x) / 2,
            y=(first_anchor.y + second_anchor.y) / 2,
            z=(first_anchor.z + second_anchor.z) / 2,
        )

        if first_pose.fist and second_pose.fist:
            return Gesture(GestureType.SHOW_DESKTOP, midpoint.x, midpoint.y, "Show desktop")

        if first_pose.index_only and second_pose.index_only:
            return Gesture(GestureType.SCREENSHOT, midpoint.x, midpoint.y, "Screenshot")

        if first_pose.open_palm and second_pose.open_palm:
            distance = first_anchor.distance_to(second_anchor)
            if distance > self._config.two_hand_far_distance:
                return Gesture(GestureType.ZOOM_IN, midpoint.x, midpoint.y, "Two-hand zoom in")
            if distance < self._config.two_hand_close_distance:
                return Gesture(GestureType.ZOOM_OUT, midpoint.x, midpoint.y, "Two-hand zoom out")
            return Gesture(GestureType.NONE, midpoint.x, midpoint.y, "Two palms ready")

        return Gesture(GestureType.NONE, midpoint.x, midpoint.y, "Two hands idle")

    def _scroll_from_peace_position(self, y: float) -> GestureType:
        if y < self._config.scroll_up_boundary:
            return GestureType.SCROLL_UP
        if y > self._config.scroll_down_boundary:
            return GestureType.SCROLL_DOWN
        return GestureType.NONE

    def _hand_pose(self, hand: HandLandmarks) -> HandPose:
        return HandPose(
            index=self._finger_extended(hand, HandPoint.INDEX_TIP, HandPoint.INDEX_PIP),
            middle=self._finger_extended(hand, HandPoint.MIDDLE_TIP, HandPoint.MIDDLE_PIP),
            ring=self._finger_extended(hand, HandPoint.RING_TIP, HandPoint.RING_PIP),
            pinky=self._finger_extended(hand, HandPoint.PINKY_TIP, HandPoint.PINKY_PIP),
            thumb=self._thumb_extended(hand),
        )

    def _finger_extended(self, hand: HandLandmarks, tip: HandPoint, pip: HandPoint) -> bool:
        wrist = hand.point(HandPoint.WRIST)
        tip_point = hand.point(tip)
        pip_point = hand.point(pip)
        distance_open = tip_point.distance_to(wrist) > pip_point.distance_to(wrist) * self._config.finger_extended_ratio
        points_up = tip_point.y < pip_point.y + 0.015
        return distance_open and points_up

    def _thumb_extended(self, hand: HandLandmarks) -> bool:
        wrist = hand.point(HandPoint.WRIST)
        thumb_tip = hand.point(HandPoint.THUMB_TIP)
        thumb_ip = hand.point(HandPoint.THUMB_IP)
        thumb_far = thumb_tip.distance_to(wrist) > thumb_ip.distance_to(wrist) * 1.08
        thumb_not_tucked = thumb_tip.distance_to(hand.point(HandPoint.INDEX_MCP)) > self._hand_scale(hand) * 0.35
        return thumb_far and thumb_not_tucked

    @staticmethod
    def _volume_from_thumb(hand: HandLandmarks) -> GestureType:
        thumb_tip = hand.point(HandPoint.THUMB_TIP)
        thumb_mcp = hand.point(HandPoint.THUMB_MCP)
        if thumb_tip.y < thumb_mcp.y - 0.04:
            return GestureType.VOLUME_UP
        if thumb_tip.y > thumb_mcp.y + 0.04:
            return GestureType.VOLUME_DOWN
        return GestureType.NONE

    def _pinch_ratio(self, hand: HandLandmarks, fingertip: HandPoint) -> float:
        return hand.pinch_distance(fingertip) / max(self._hand_scale(hand), 0.001)

    @staticmethod
    def _hand_scale(hand: HandLandmarks) -> float:
        wrist_to_middle = hand.point(HandPoint.WRIST).distance_to(hand.point(HandPoint.MIDDLE_MCP))
        palm_width = hand.point(HandPoint.INDEX_MCP).distance_to(hand.point(HandPoint.PINKY_MCP))
        return max(wrist_to_middle, palm_width)

    @staticmethod
    def _cursor_anchor(hand: HandLandmarks) -> Point:
        wrist = hand.point(HandPoint.WRIST)
        index = hand.point(HandPoint.INDEX_MCP)
        pinky = hand.point(HandPoint.PINKY_MCP)
        return Point(
            x=(wrist.x + index.x + pinky.x) / 3,
            y=(wrist.y + index.y + pinky.y) / 3,
            z=(wrist.z + index.z + pinky.z) / 3,
        )

    @staticmethod
    def _scroll_label(gesture_type: GestureType) -> str:
        if gesture_type is GestureType.SCROLL_UP:
            return "Peace scroll up"
        if gesture_type is GestureType.SCROLL_DOWN:
            return "Peace scroll down"
        return "Peace scroll ready"

    @staticmethod
    def _volume_label(gesture_type: GestureType) -> str:
        if gesture_type is GestureType.VOLUME_UP:
            return "Thumb volume up"
        if gesture_type is GestureType.VOLUME_DOWN:
            return "Thumb volume down"
        return "Thumb neutral"

    def _directional_gesture(self, x: float, left: GestureType, right: GestureType) -> GestureType:
        if x < self._config.directional_left_boundary:
            return left
        if x > self._config.directional_right_boundary:
            return right
        return GestureType.NONE

    @staticmethod
    def _tab_label(gesture_type: GestureType) -> str:
        if gesture_type is GestureType.TAB_LEFT:
            return "Previous tab"
        if gesture_type is GestureType.TAB_RIGHT:
            return "Next tab"
        return "Rock sign: move left/right"

    @staticmethod
    def _app_label(gesture_type: GestureType) -> str:
        if gesture_type is GestureType.APP_LEFT:
            return "Previous app"
        if gesture_type is GestureType.APP_RIGHT:
            return "Next app"
        return "Three fingers: move left/right"
