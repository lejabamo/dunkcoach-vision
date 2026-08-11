"""Unit tests for the video frame iteration module."""

import contextlib
import os
import tempfile
import typing
from collections.abc import Generator
from unittest.mock import MagicMock, patch

import cv2
import numpy as np
import pytest

from dunkcoach.ingestion import VideoIngestionError
from dunkcoach.processing import iterate_video_frames


@pytest.fixture
def synthetic_video_path() -> Generator[str, None, None]:
    """Generates a temporary valid 1-second 30fps 100x100 blank video."""
    temp_dir = tempfile.mkdtemp()
    temp_file = os.path.join(temp_dir, "synthetic_test_video.mp4")

    fps = 30.0
    width = 100
    height = 100
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")  # type: ignore[attr-defined]

    writer = cv2.VideoWriter(temp_file, fourcc, fps, (width, height))
    try:
        for _ in range(30):
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            writer.write(frame)
    finally:
        writer.release()

    yield temp_file

    # Cleanup
    if os.path.exists(temp_file):
        os.remove(temp_file)
    with contextlib.suppress(OSError):
        os.rmdir(temp_dir)


@pytest.fixture
def corrupted_file_path() -> Generator[str, None, None]:
    """Generates a temporary corrupted file that cannot be opened as a video."""
    temp_dir = tempfile.mkdtemp()
    temp_file = os.path.join(temp_dir, "corrupted_file.mp4")

    with open(temp_file, "wb") as f:
        f.write(b"CORRUPTED HEADER DATA THAT IS NOT A VALID VIDEO CONTAINER")

    yield temp_file

    # Cleanup
    if os.path.exists(temp_file):
        os.remove(temp_file)
    with contextlib.suppress(OSError):
        os.rmdir(temp_dir)


def test_iterate_video_frames_success(synthetic_video_path: str) -> None:
    """Verifies sequential decoding, indexing, frame count, and timestamps."""
    frames = list(iterate_video_frames(synthetic_video_path))

    assert len(frames) == 30

    for idx, frame in enumerate(frames):
        # 1. Test sequential frame indices
        assert frame.frameIndex == idx

        # 3. Test frame object availability
        assert frame.image.shape == (100, 100, 3)

        # 4. Test raw timestamp preservation (non-negative and increasing)
        assert frame.timestamp >= 0
        if idx > 0:
            assert frame.timestamp > frames[idx - 1].timestamp


def test_iterate_video_frames_resource_cleanup(synthetic_video_path: str) -> None:
    """Verifies that resources are freed for immediate file deletion."""
    # Fully consume the iterator
    for _ in iterate_video_frames(synthetic_video_path):
        pass

    # Test resource cleanup: try to remove the file to ensure no file lock remains
    try:
        os.remove(synthetic_video_path)
    except PermissionError:
        pytest.fail("File resource lock was not released correctly.")


def test_iterate_video_frames_nonexistent_file() -> None:
    """Verifies that iterating a nonexistent file raises FileNotFoundError."""
    nonexistent_path = "this/file/does/not/exist/at/all.mp4"
    with pytest.raises(FileNotFoundError):
        list(iterate_video_frames(nonexistent_path))


def test_iterate_video_frames_corrupted_file(corrupted_file_path: str) -> None:
    """Verifies that a corrupted file raises a VideoIngestionError on iteration."""
    with pytest.raises(VideoIngestionError):
        list(iterate_video_frames(corrupted_file_path))


def test_iterate_video_frames_partial_consumption_cleanup(
    synthetic_video_path: str,
) -> None:
    """Verifies that resources are cleaned up even if iterator is partially consumed."""
    generator = iterate_video_frames(synthetic_video_path)

    # Read first 5 frames
    for idx in range(5):
        frame = next(generator)
        assert frame.frameIndex == idx

    # Close the generator prematurely (this triggers finally block)
    generator.close()

    # Try to delete file to prove it's unlocked
    try:
        os.remove(synthetic_video_path)
    except PermissionError:
        pytest.fail(
            "File resource lock was not released on premature generator closure."
        )


def test_iterate_video_frames_first_frame_decoder_failure() -> None:
    """Verifies that failing to read the first frame raises VideoIngestionError."""
    mock_cap = MagicMock()
    mock_cap.isOpened.return_value = True
    mock_cap.get.side_effect = lambda prop: (
        10 if prop == cv2.CAP_PROP_FRAME_COUNT else 0.0
    )
    mock_cap.read.return_value = (False, None)

    with (
        patch("os.path.exists", return_value=True),
        patch("cv2.VideoCapture", return_value=mock_cap),
    ):
        with pytest.raises(VideoIngestionError) as exc_info:
            list(iterate_video_frames("dummy_path.mp4"))
        assert "first frame" in str(exc_info.value)

    # Assert cleanup on failure was called
    mock_cap.release.assert_called_once()


def test_iterate_video_frames_mid_stream_decoder_failure() -> None:
    """Verifies mid-stream read failures raise VideoIngestionError and release locks."""
    mock_cap = MagicMock()
    mock_cap.isOpened.return_value = True
    mock_cap.get.side_effect = lambda prop: (
        10 if prop == cv2.CAP_PROP_FRAME_COUNT else 0.0
    )

    # Return 5 frames successfully, then return False mid-stream
    read_side_effect: list[tuple[bool, typing.Any]] = []
    for _ in range(5):
        read_side_effect.append((True, np.zeros((10, 10, 3), dtype=np.uint8)))
    read_side_effect.append((False, None))
    mock_cap.read.side_effect = read_side_effect

    with (
        patch("os.path.exists", return_value=True),
        patch("cv2.VideoCapture", return_value=mock_cap),
    ):
        with pytest.raises(VideoIngestionError) as exc_info:
            list(iterate_video_frames("dummy_path.mp4"))
        assert "mid-stream" in str(exc_info.value)
        assert "Read 5 out of 10" in str(exc_info.value)

    # Assert cleanup on failure was called
    mock_cap.release.assert_called_once()


def test_iterate_video_frames_timestamp_limitation_preserved() -> None:
    """Verifies raw timestamps are preserved exactly as-is."""
    mock_cap = MagicMock()
    mock_cap.isOpened.return_value = True
    mock_cap.get.side_effect = lambda prop: (
        2
        if prop == cv2.CAP_PROP_FRAME_COUNT
        else (-1.0 if prop == cv2.CAP_PROP_POS_MSEC else 0.0)
    )

    mock_cap.read.side_effect = [
        (True, np.zeros((10, 10, 3), dtype=np.uint8)),
        (True, np.zeros((10, 10, 3), dtype=np.uint8)),
        (False, None),
    ]

    with (
        patch("os.path.exists", return_value=True),
        patch("cv2.VideoCapture", return_value=mock_cap),
    ):
        frames = list(iterate_video_frames("dummy_path.mp4"))
        assert len(frames) == 2
        # Verify timestamps are -1.0 as returned by the mock, and not derived
        assert frames[0].timestamp == -1.0
        assert frames[1].timestamp == -1.0

    mock_cap.release.assert_called_once()
