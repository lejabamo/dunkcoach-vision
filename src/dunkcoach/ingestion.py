"""Video Ingestion module for DunkCoach Vision Lab.

Handles video loading, container metadata parsing, and integrity validation.
"""

import os
import uuid

import cv2

from dunkcoach.domain import VideoSession


class VideoIngestionError(Exception):
    """Custom exception raised for video ingestion failures."""

    pass


def load_video_session(video_path: str, session_id: str | None = None) -> VideoSession:
    """Loads a local video file and extracts container metadata.

    Args:
        video_path: Path to the local video file.
        session_id: Optional unique identifier for the session.

    Returns:
        VideoSession: Instantiated and validated VideoSession domain model.

    Raises:
        FileNotFoundError: If the file does not exist at video_path.
        VideoIngestionError: If the video cannot be opened, or metadata is invalid.
    """
    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video file not found at: {video_path}")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise VideoIngestionError(f"Failed to open video file at: {video_path}")

    try:
        fps = float(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        # Check metadata validity
        if fps <= 0 or fps != fps:  # Check for <=0 or NaN
            raise VideoIngestionError(
                f"Invalid or missing frame rate ({fps}) "
                f"extracted from: {video_path}"
            )
        if width <= 0 or height <= 0:
            raise VideoIngestionError(
                f"Invalid video dimensions ({width}x{height}) "
                f"extracted from: {video_path}"
            )

        # Calculate duration if frame_count is valid
        duration = None
        if frame_count > 0:
            duration = frame_count / fps

        # Extract codec
        fourcc_int = int(cap.get(cv2.CAP_PROP_FOURCC))
        codec = None
        if fourcc_int != 0:
            # Convert fourcc integer to 4-character string safely
            chars = []
            for i in range(4):
                val = (fourcc_int >> (8 * i)) & 0xFF
                if 32 <= val <= 126:  # Printables
                    chars.append(chr(val))
                else:
                    chars.append("?")
            codec = "".join(chars)

        if session_id is None:
            session_id = str(uuid.uuid4())

        return VideoSession(
            sessionId=session_id,
            videoPath=video_path,
            frameRate=fps,
            width=width,
            height=height,
            frameCount=frame_count if frame_count > 0 else None,
            duration=duration,
            codec=codec,
        )
    finally:
        cap.release()
