"""Unit tests for the video ingestion and metadata parsing modules."""

import contextlib
import os
import tempfile
from collections.abc import Generator

import cv2
import numpy as np
import pytest

from dunkcoach.ingestion import VideoIngestionError, load_video_session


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


def test_load_video_session_success(synthetic_video_path: str) -> None:
    """Verifies that valid video metadata is parsed correctly."""
    session = load_video_session(synthetic_video_path)

    assert session.videoPath == synthetic_video_path
    assert session.frameRate == 30.0
    assert session.width == 100
    assert session.height == 100
    assert session.frameCount == 30
    assert session.duration == 1.0
    assert session.sessionId is not None
    assert isinstance(session.sessionId, str)
    assert len(session.sessionId) > 0


def test_load_video_session_custom_id(synthetic_video_path: str) -> None:
    """Verifies that load_video_session preserves a provided custom session ID."""
    custom_id = "test-session-1234"
    session = load_video_session(synthetic_video_path, session_id=custom_id)
    assert session.sessionId == custom_id


def test_load_video_session_nonexistent_file() -> None:
    """Verifies that a nonexistent file raises FileNotFoundError."""
    nonexistent_path = "this/file/does/not/exist/at/all.mp4"
    with pytest.raises(FileNotFoundError):
        load_video_session(nonexistent_path)


def test_load_video_session_corrupted_file(corrupted_file_path: str) -> None:
    """Verifies that an unreadable/corrupted file raises VideoIngestionError."""
    with pytest.raises(VideoIngestionError):
        load_video_session(corrupted_file_path)
