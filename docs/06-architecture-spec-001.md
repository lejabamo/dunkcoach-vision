# Architecture: SPEC-001 (CMJ/SJ Flight-Time Measurement)

This document details the architectural components for SPEC-001, which is strictly limited to Countermovement Jump (CMJ) and Squat Jump (SJ) flight-time and jump-height estimation using temporal analysis of local video.

## 1. Architectural Boundaries

The architecture maintains a strict separation between persistent, auditable outcome data (**Domain Model**) and the transient, frame-by-frame data structures required for signal processing (**Processing Model**).

- **Domain Model (Persistent)**: `Athlete`, `VideoSession`, `JumpEvent`, `MetricSuite`.
- **Processing Model (Internal)**: `VideoFrame`, `PoseLandmarks`, `LandmarkConfidence`, `FilteredLandmarks`, `ContactSignal`, `EventCandidate`.

## 2. Pipeline Components

### 2.1 Video Ingestion
- **Responsibility**: Load the local video file, extract metadata (fps, resolution), and prepare for frame extraction.
- **Inputs**: Local video file path (`String videoPath`).
- **Outputs**: `VideoSession` entity.
- **Failure Modes**: Unsupported video codec, missing/corrupt framerate metadata, file not found.
- **Testability**: Unit tests using mock video files of various codecs and known framerates.
- **Scientific Assumptions**: The video possesses a constant frame rate (CFR) throughout its duration.

### 2.2 Frame Processing
- **Responsibility**: Decode video into sequential frames, maintaining exact frame index mapping and timestamping.
- **Inputs**: `VideoSession`.
- **Outputs**: Stream of `VideoFrame` entities.
- **Failure Modes**: Dropped frames during decoding, out-of-memory errors for exceptionally large video files.
- **Testability**: Verify the extracted frame count matches the expected `duration * framerate`.
- **Scientific Assumptions**: Frame timestamps are linearly distributed without temporal compression artifacts.

### 2.3 Pose Estimation
- **Responsibility**: Apply the MediaPipe estimation pipeline to extract raw 2D pose landmarks from each frame.
- **Inputs**: `VideoFrame`.
- **Outputs**: `PoseLandmarks`, `LandmarkConfidence`.
- **Failure Modes**: No person detected, multiple people detected (ambiguity), severe occlusion of lower limbs preventing tracking.
- **Testability**: Unit tests using static benchmark images with known ground-truth landmark positions.
- **Scientific Assumptions**: MediaPipe's 2D topology accurately and consistently tracks the athlete's anatomical joint centers during vertical motion.

### 2.4 Landmark Filtering
- **Responsibility**: Smooth raw 2D landmark trajectories using a low-pass filter (e.g., Savitzky-Golay) to reduce spatial tracking jitter without attenuating signal peaks.
- **Inputs**: Stream of `PoseLandmarks` and `LandmarkConfidence`.
- **Outputs**: `FilteredLandmarks`.
- **Failure Modes**: Over-smoothing (blurring the distinct takeoff/landing events), edge effects at the start or end of the video sequence.
- **Testability**: Apply the filter to synthetic noisy sine waves and assert peak/valley preservation.
- **Scientific Assumptions**: Tracking jitter is high-frequency noise, whereas the true motion of the athlete is lower-frequency.

### 2.5 Contact Signal
- **Responsibility**: Derive a 1D time-series signal representing the vertical displacement of key lower-limb landmarks (e.g., ankles, toes) to indicate ground contact status.
- **Inputs**: Stream of `FilteredLandmarks`.
- **Outputs**: `ContactSignal`.
- **Failure Modes**: Athlete moves out of frame causing signal loss, or the camera pans vertically creating false displacement signals.
- **Testability**: Validate signal generation logic on synthetic coordinate trajectories with known inflection points.
- **Scientific Assumptions**: The vertical displacement of distal lower-limb landmarks in the 2D image plane is a reliable proxy for center-of-mass separation from the ground.

### 2.6 Takeoff/Landing Detection
- **Responsibility**: Analyze the `ContactSignal` to detect the exact frame indices where foot-ground separation (takeoff) and re-contact (landing) occur.
- **Inputs**: `ContactSignal`.
- **Outputs**: `EventCandidate` (which maps to `JumpEvent`).
- **Failure Modes**: Ambiguous inflection points (e.g., deep bent-knee landing obscuring contact), or detecting false jumps (e.g., stepping, bounding).
- **Testability**: Compare detected event frames against manually annotated ground-truth datasets.
- **Scientific Assumptions**: Takeoff and landing manifest as distinct, mathematically identifiable kinematic inflection points in the filtered 2D trajectory.

### 2.7 Flight-Time Calculation
- **Responsibility**: Compute the duration of the flight phase in seconds.
- **Inputs**: `JumpEvent` (`takeoffFrame`, `landingFrame`), `VideoSession` (`frameRate`).
- **Outputs**: `flightTime` component of `MetricSuite`.
- **Failure Modes**: `takeoffFrame` >= `landingFrame` (invalid sequence), missing frame rate metadata.
- **Testability**: Unit tests with hardcoded frame indices and frame rates.
- **Scientific Assumptions**: No dropped frames occurred between the takeoff and landing events.

### 2.8 Jump-Height Calculation
- **Responsibility**: Derive vertical jump height from flight time using standard kinematic gravity equations.
- **Inputs**: `flightTime`.
- **Outputs**: `verticalJumpHeight` component of `MetricSuite`.
- **Failure Modes**: Negative flight time input resulting in an undefined or erroneous height.
- **Testability**: Assert output mathematically against manually calculated heights for known flight times.
- **Scientific Assumptions**: The athlete's center of mass height at takeoff is exactly identical to their center of mass height at landing ($h = \frac{1}{8} g t^2_{flight}$).

### 2.9 Quality Gate
- **Responsibility**: Validate the computed metrics against physical limits and minimum tracking confidence thresholds.
- **Inputs**: `MetricSuite`, `LandmarkConfidence` (during the jump phase).
- **Outputs**: Validation flag (Pass/Fail) and warning messages.
- **Failure Modes**: Rejecting valid elite jumps, or accepting physically impossible noise.
- **Testability**: Unit test boundary conditions (e.g., rejecting a 0.1s flight time or a 1.5s flight time).
- **Scientific Assumptions**: Human jumping capabilities fall within established physiological bounds.

### 2.10 Auditable Result
- **Responsibility**: Package the final `MetricSuite`, `JumpEvent`, and `VideoSession` metadata into a reproducible, traceable format linking to the configuration used.
- **Inputs**: `MetricSuite`, `JumpEvent`, `VideoSession`, pipeline configuration hash.
- **Outputs**: Serialized report (e.g., JSON format).
- **Failure Modes**: Serialization errors, missing metadata fields.
- **Testability**: Schema validation of the output structure.
- **Scientific Assumptions**: The recorded pipeline configuration and random seeds fully and deterministically reproduce the output.
