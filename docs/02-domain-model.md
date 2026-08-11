# Domain and Processing Models

This document outlines the core entities, relationships, and processing models used throughout DunkCoach Vision Lab for CMJ/SJ flight-time estimation.

## 1. Domain Model vs. Processing Model

DunkCoach Vision Lab strictly separates persistent data representations (the **Domain Model**) from active pipeline tracking steps (the **Processing Model**).

```mermaid
classDiagram
    direction TB
    %% Domain Model Classes
    class Athlete {
        +String athleteId
        +String name
    }
    class VideoSession {
        +String sessionId
        +float frameRate
        +String videoPath
    }
    class JumpEvent {
        +float takeoffFrame
        +float landingFrame
    }
    class MetricSuite {
        +float flightTime
        +float verticalJumpHeight
    }

    %% Processing Model Classes
    class VideoFrame {
        +int frameIndex
        +ImageBuffer image
        +float timestamp
    }
    class PoseLandmarks {
        +List landmarks
    }
    class LandmarkConfidence {
        +float visibility
        +float presence
    }
    class FilteredLandmarks {
        +List smoothedLandmarks
    }
    class ContactSignal {
        +List signalValues
    }
    class EventCandidate {
        +int frameIndex
        +float confidence
        +String eventType
    }

    Athlete --> VideoSession : performs
    VideoSession --> JumpEvent : segments
    JumpEvent --> MetricSuite : computes

    VideoSession ..> VideoFrame : decodes
    VideoFrame ..> PoseLandmarks : extracts
    PoseLandmarks ..> LandmarkConfidence : contains
    PoseLandmarks ..> FilteredLandmarks : filters
    FilteredLandmarks ..> ContactSignal : generates
    ContactSignal ..> EventCandidate : detects
    EventCandidate ..> JumpEvent : maps_to
```

## 2. Domain Model Entity Definitions

The **Domain Model** represents the persistent entities and outcome metrics.

- **Athlete**: The subject performing the jump session.
- **VideoSession**: Metadata and temporal attributes (frame rate) of the source video file.
- **JumpEvent**: The segmented temporal events, specifically defined by the `takeoffFrame` and the `landingFrame`.
- **MetricSuite**: Outcomes computed directly from the jump event:
  - **Flight Time** ($t_{flight}$): Calculated as:
    $$t_{flight} = \frac{\text{landingFrame} - \text{takeoffFrame}}{\text{frameRate}}$$
  - **Vertical Jump Height** ($h$): Derived via gravity kinematic equation (under the assumption of identical takeoff and landing center-of-mass height):
    $$h = \frac{1}{8} g t_{flight}^2$$
    *(where $g = 9.80665\ m/s^2$)*

## 3. Processing Model Definitions

The **Processing Model** defines transient, frame-by-frame computational states used by the MediaPipe-based CMJ/SJ detection pipeline to isolate events. These are internal and are *not* persisted.

- **VideoFrame**: A decoded video frame with its 0-indexed frame count and timing.
- **PoseLandmarks**: Raw 2D joint coordinate lists output by the MediaPipe estimation pipeline for a frame.
- **LandmarkConfidence**: The detection confidence score associated with each keypoint coordinate.
- **FilteredLandmarks**: Coordinate values smoothed over a moving temporal window to minimize spatial tracking jitter.
- **ContactSignal**: A derived time-series signal (e.g., knee or ankle height/velocity variation) used to evaluate foot-ground separation status.
- **EventCandidate**: Frame indices flagged as potential takeoff or landing transitions based on inflection points in the contact signal.

## 4. Physical Units
- **Time**: Seconds ($s$)
- **Frame Reference**: Count (integer frames)
- **Derived Distance**: Meters ($m$)

