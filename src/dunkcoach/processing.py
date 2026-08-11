"""Processing Model and algorithms for DunkCoach Vision Lab.

Defines transient processing objects and video frame iteration.
"""

import os
import typing
from collections.abc import Generator
from dataclasses import dataclass

import cv2
import numpy as np
from numpy.typing import NDArray

from dunkcoach.ingestion import VideoIngestionError


@dataclass(frozen=True)
class VideoFrame:
    """Represents a decoded video frame with its sequence index and raw timestamp."""

    frameIndex: int
    image: NDArray[np.uint8]
    timestamp: float  # Raw timestamp in milliseconds from container


def iterate_video_frames(video_path: str) -> Generator[VideoFrame, None, None]:
    """Decodes video frames sequentially and yields VideoFrame objects.

    Args:
        video_path: Path to the local video file.

    Yields:
        VideoFrame: Dataclass containing the frame index, image buffer, and timestamp.

    Raises:
        FileNotFoundError: If the file does not exist.
        VideoIngestionError: If a decoder or read failure is detected.
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found at: {video_path}")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise VideoIngestionError(
            f"Failed to open video file for frame iteration at: {video_path}"
        )

    try:
        frame_idx = 0
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        while True:
            ret, frame = cap.read()
            if not ret:
                # 1. First-frame decoder failure
                if frame_idx == 0:
                    raise VideoIngestionError(
                        "Decoder failed to read the first frame from video."
                    )
                # 2. Mid-stream decoder failure (read ended before reaching
                # expected frame count).
                if total_frames > 0 and frame_idx < total_frames:
                    raise VideoIngestionError(
                        f"Decoder failed mid-stream. Read {frame_idx} "
                        f"out of {total_frames} expected frames."
                    )
                # 3. Legitimate end-of-stream (EOF)
                break

            # Retrieve the raw container timestamp of the frame just read
            # (in milliseconds). We preserve container limitations explicitly
            # and do not fabricate timestamps if they are invalid or missing.
            raw_timestamp = float(cap.get(cv2.CAP_PROP_POS_MSEC))

            yield VideoFrame(
                frameIndex=frame_idx,
                image=typing.cast(NDArray[np.uint8], frame),
                timestamp=raw_timestamp,
            )
            frame_idx += 1
    finally:
        cap.release()
