"""Domain Model for DunkCoach Vision Lab.

Defines the persistent, auditable outcome data models.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Athlete:
    """Represents the athlete performing the jump session."""

    athleteId: str
    name: str


@dataclass(frozen=True)
class VideoSession:
    """Represents the metadata and temporal attributes of a video session."""

    sessionId: str
    videoPath: str
    frameRate: float  # Explicitly preserved reported FPS
    width: int
    height: int
    frameCount: int | None = None
    duration: float | None = None
    codec: str | None = None


@dataclass(frozen=True)
class JumpEvent:
    """Represents the segmented temporal frames of takeoff and landing."""

    takeoffFrame: int | None = None
    landingFrame: int | None = None


@dataclass(frozen=True)
class MetricSuite:
    """Represents outcomes computed directly from the jump event.

    Uses None to represent an explicit 'not yet calculated' state instead of 0.0.
    """

    flightTime: float | None = None
    verticalJumpHeight: float | None = None
