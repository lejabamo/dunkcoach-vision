"""MediaPipe Pose Landmark extraction for DunkCoach Vision Lab.

Transforms VideoFrame objects into transient processing representations
of the athlete's lower body kinematics without spatial conversion.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import cv2
import mediapipe as mp  # type: ignore[import-untyped]

from dunkcoach.processing import VideoFrame


@dataclass(frozen=True)
class Point2D:
    """Represents a 2D coordinate in normalized image space (0.0 to 1.0)."""

    x: float
    y: float


@dataclass(frozen=True)
class PoseLandmarks:
    """Raw coordinates for the required distal lower-limb nodes."""

    leftAnkle: Point2D
    rightAnkle: Point2D
    leftHeel: Point2D
    rightHeel: Point2D
    leftFootIndex: Point2D
    rightFootIndex: Point2D


@dataclass(frozen=True)
class LandmarkVisibility:
    """Visibility/confidence scores for the tracked nodes (0.0 to 1.0)."""

    leftAnkle: float
    rightAnkle: float
    leftHeel: float
    rightHeel: float
    leftFootIndex: float
    rightFootIndex: float


@dataclass(frozen=True)
class FramePoseResult:
    """The complete processing result for a single video frame."""

    frameIndex: int
    timestamp: float
    landmarks: PoseLandmarks | None
    visibility: LandmarkVisibility | None


class PoseEstimationError(Exception):
    """Custom exception raised for MediaPipe runtime failures."""

    pass


class MediaPipePoseAdapter:
    """Adapter for running MediaPipe Pose on VideoFrame streams."""

    def __init__(self, config: Mapping[str, Any] | None = None) -> None:
        """Initialize the MediaPipe adapter with optional configurations.

        Args:
            config: A dictionary containing initialization parameters.
                    Supported keys: min_detection_confidence, min_tracking_confidence,
                    model_complexity, static_image_mode.
        """
        if config is None:
            config = {}

        self.min_detection_confidence = config.get("min_detection_confidence", 0.5)
        self.min_tracking_confidence = config.get("min_tracking_confidence", 0.5)
        self.model_complexity = config.get("model_complexity", 1)
        self.static_image_mode = config.get("static_image_mode", False)

        self.pose = mp.solutions.pose.Pose(
            static_image_mode=self.static_image_mode,
            model_complexity=self.model_complexity,
            min_detection_confidence=self.min_detection_confidence,
            min_tracking_confidence=self.min_tracking_confidence,
        )

    def __enter__(self) -> "MediaPipePoseAdapter":
        """Enter the context manager to allocate MediaPipe resources."""
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit the context manager and release MediaPipe resources."""
        self.pose.close()

    def process(self, frame: VideoFrame) -> FramePoseResult:
        """Processes a single video frame to extract pose landmarks.

        Args:
            frame: The VideoFrame processing object containing the BGR image array.

        Returns:
            FramePoseResult: An immutable snapshot containing the normalized coordinates
                             and confidence scores, decoupled from each other.

        Raises:
            PoseEstimationError: If MediaPipe crashes or returns malformed
                                 data structures.
        """
        # OpenCV provides BGR. MediaPipe expects RGB.
        image_rgb = cv2.cvtColor(frame.image, cv2.COLOR_BGR2RGB)
        # Set to non-writeable to optimize MediaPipe processing
        image_rgb.flags.writeable = False

        try:
            results = self.pose.process(image_rgb)
        except RuntimeError as e:
            raise PoseEstimationError(f"MediaPipe failed to process frame: {e}") from e

        if not results.pose_landmarks:
            return FramePoseResult(
                frameIndex=frame.frameIndex,
                timestamp=frame.timestamp,
                landmarks=None,
                visibility=None,
            )

        lm_array = results.pose_landmarks.landmark

        try:
            # 27: left_ankle, 28: right_ankle
            # 29: left_heel, 30: right_heel
            # 31: left_foot_index, 32: right_foot_index
            landmarks = PoseLandmarks(
                leftAnkle=Point2D(x=lm_array[27].x, y=lm_array[27].y),
                rightAnkle=Point2D(x=lm_array[28].x, y=lm_array[28].y),
                leftHeel=Point2D(x=lm_array[29].x, y=lm_array[29].y),
                rightHeel=Point2D(x=lm_array[30].x, y=lm_array[30].y),
                leftFootIndex=Point2D(x=lm_array[31].x, y=lm_array[31].y),
                rightFootIndex=Point2D(x=lm_array[32].x, y=lm_array[32].y),
            )

            visibility = LandmarkVisibility(
                leftAnkle=lm_array[27].visibility,
                rightAnkle=lm_array[28].visibility,
                leftHeel=lm_array[29].visibility,
                rightHeel=lm_array[30].visibility,
                leftFootIndex=lm_array[31].visibility,
                rightFootIndex=lm_array[32].visibility,
            )
        except IndexError as e:
            raise PoseEstimationError(
                "MediaPipe returned insufficient landmarks."
            ) from e

        return FramePoseResult(
            frameIndex=frame.frameIndex,
            timestamp=frame.timestamp,
            landmarks=landmarks,
            visibility=visibility,
        )
