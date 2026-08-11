from collections import namedtuple
from unittest.mock import MagicMock, patch

import numpy as np
import pytest

from dunkcoach.pose import (
    MediaPipePoseAdapter,
    Point2D,
    PoseEstimationError,
)
from dunkcoach.processing import VideoFrame


# Mock data structures to simulate MediaPipe's output
class MockLandmark:
    def __init__(self, x: float, y: float, visibility: float):
        self.x = x
        self.y = y
        self.visibility = visibility


MockPoseLandmarks = namedtuple("MockPoseLandmarks", ["landmark"])
MockResults = namedtuple("MockResults", ["pose_landmarks"])


@pytest.fixture
def dummy_frame() -> VideoFrame:
    # A dummy image (e.g., 10x10 pixels BGR)
    image = np.zeros((10, 10, 3), dtype=np.uint8)
    return VideoFrame(frameIndex=5, image=image, timestamp=166.67)


@patch("dunkcoach.pose.mp")
def test_mediapipe_adapter_valid_frame(
    mock_mp: MagicMock, dummy_frame: VideoFrame
) -> None:
    # Create an array of 33 mock landmarks (MediaPipe BlazePose topology)
    landmarks = [
        MockLandmark(x=float(i), y=float(i), visibility=0.9) for i in range(33)
    ]

    # Mock the MediaPipe Pose object
    mock_pose = mock_mp.solutions.pose.Pose.return_value
    mock_pose.process.return_value = MockResults(
        pose_landmarks=MockPoseLandmarks(landmark=landmarks)
    )

    with MediaPipePoseAdapter() as adapter:
        result = adapter.process(dummy_frame)

    assert result.frameIndex == 5
    assert result.timestamp == 166.67
    assert result.landmarks is not None
    assert result.visibility is not None

    # Verify the indices were mapped correctly
    # 27: left_ankle, 28: right_ankle, etc.
    assert result.landmarks.leftAnkle == Point2D(27.0, 27.0)
    assert result.landmarks.rightAnkle == Point2D(28.0, 28.0)
    assert result.landmarks.leftHeel == Point2D(29.0, 29.0)
    assert result.landmarks.rightHeel == Point2D(30.0, 30.0)
    assert result.landmarks.leftFootIndex == Point2D(31.0, 31.0)
    assert result.landmarks.rightFootIndex == Point2D(32.0, 32.0)

    # Verify visibility was mapped correctly
    assert result.visibility.leftAnkle == 0.9

    # Verify OpenCV BGR to RGB conversion was called
    # (By checking if the array passed to process is non-writeable)
    call_args = mock_pose.process.call_args[0]
    processed_image = call_args[0]
    assert processed_image.flags.writeable is False

    # Verify close was called via context manager
    mock_pose.close.assert_called_once()


@patch("dunkcoach.pose.mp")
def test_mediapipe_adapter_no_person(
    mock_mp: MagicMock, dummy_frame: VideoFrame
) -> None:
    mock_pose = mock_mp.solutions.pose.Pose.return_value
    # When no person is detected, pose_landmarks is None
    mock_pose.process.return_value = MockResults(pose_landmarks=None)

    with MediaPipePoseAdapter() as adapter:
        result = adapter.process(dummy_frame)

    assert result.landmarks is None
    assert result.visibility is None
    assert result.frameIndex == 5
    assert result.timestamp == 166.67


@patch("dunkcoach.pose.mp")
def test_mediapipe_adapter_runtime_error(
    mock_mp: MagicMock, dummy_frame: VideoFrame
) -> None:
    mock_pose = mock_mp.solutions.pose.Pose.return_value
    # Simulate an internal mediapipe crash
    mock_pose.process.side_effect = RuntimeError("Internal ML Failure")

    with (
        MediaPipePoseAdapter() as adapter,
        pytest.raises(PoseEstimationError, match="MediaPipe failed"),
    ):
        adapter.process(dummy_frame)


@patch("dunkcoach.pose.mp")
def test_mediapipe_adapter_insufficient_landmarks(
    mock_mp: MagicMock, dummy_frame: VideoFrame
) -> None:
    # MediaPipe supposedly returns 33 landmarks, what if it returns fewer?
    landmarks = [MockLandmark(x=1.0, y=1.0, visibility=1.0) for _ in range(5)]
    mock_pose = mock_mp.solutions.pose.Pose.return_value
    mock_pose.process.return_value = MockResults(
        pose_landmarks=MockPoseLandmarks(landmark=landmarks)
    )

    with (
        MediaPipePoseAdapter() as adapter,
        pytest.raises(PoseEstimationError, match="insufficient landmarks"),
    ):
        adapter.process(dummy_frame)
