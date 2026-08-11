# SPEC-001 Implementation Backlog

This document defines the implementation backlog for SPEC-001, breaking the CMJ/SJ flight-time estimation architecture into small, independently testable tasks.

The backlog is organized into four thematic groups:
1. **FOUNDATION**: Setup, ingestion, framing, basic representations, and output.
2. **CORE**: Processing adapters, metrics calculation, and quality gates.
3. **EXPERIMENTAL**: Noise filtering, candidate selection algorithms, and sequence validation.
4. **VALIDATION**: Unit testing, system integrations, and ground-truth comparison harnesses.

---

## 1. FOUNDATION TASKS

### TSK-001: Project Environment and Runtime Setup
- **ID**: `TSK-001`
- **Objective**: Configure Python development environment, install packages, and set up formatting, linting, and testing tooling.
- **Inputs**: Python standard runtime.
- **Outputs**: Configuration files (`pyproject.toml`, lock files, static analysis configs).
- **Dependencies**: None.
- **Acceptance Criteria**: The project workspace compiles, lints successfully, and running a dummy test suite (via `pytest`) passes without errors.
- **Tests Required**: A trivial mock test verifying pytest framework functionality.
- **Scientific Assumptions**: Modern Python environment provides deterministic numerical libraries.
- **Type**: Deterministic

### TSK-002: Video Ingestion and Metadata Parsing
- **ID**: `TSK-002`
- **Objective**: Load local video file paths and extract container metadata (frame rate as explicit metadata, resolution, duration, frame count).
- **Inputs**: Local video file path (`String videoPath`).
- **Outputs**: `VideoSession` domain entity containing explicit video metadata including `frameRate` (FPS).
- **Dependencies**: TSK-001
- **Acceptance Criteria**: The function parses test video files and correctly populates `VideoSession` attributes (specifically explicit metadata such as `frameRate`).
- **Tests Required**: Unit tests checking behavior on supported formats (MP4, AVI) and error handling on corrupt or unsupported file extensions.
- **Scientific Assumptions**: The target video uses a constant frame rate (CFR) throughout its entire duration.
- **Type**: Deterministic

### TSK-003: Video Frame Iterator
- **ID**: `TSK-003`
- **Objective**: Implement a sequential frame generator/iterator to decode video streams frame-by-frame, preserving raw attributes.
- **Inputs**: `VideoSession`.
- **Outputs**: Stream of `VideoFrame` processing model objects (containing both `frameIndex` and raw `timestamp` retrieved directly from the video container).
- **Dependencies**: TSK-002
- **Acceptance Criteria**: 
  - Exhaustively iterating through the decoder retrieves the exact number of frames predicted by the metadata, preserving ordering.
  - The decoded frames preserve both `frameIndex` and raw `timestamp`. The container timestamps must not be assumed to be equivalent to `frameIndex / FPS`.
- **Tests Required**: Iterate through short test video files and assert sequence indices and raw timestamp bounds.
- **Scientific Assumptions**: Decoded frames correspond sequentially to the video timestamps as extracted from the container.
- **Type**: Deterministic

### TSK-004: Pose Landmarks and Confidence Data Classes
- **ID**: `TSK-004`
- **Objective**: Implement the coordinate and confidence structures to hold raw landmark states.
- **Inputs**: 2D image-space coordinates data (lists/arrays representing x, y positions).
- **Outputs**: Instance of `PoseLandmarks` and `LandmarkConfidence` processing model objects.
- **Dependencies**: TSK-001
- **Acceptance Criteria**: Objects support type checking and restrict coordinate entries to valid boundaries. Landmark coordinate normalization is excluded from foundation tasks and belongs to downstream pose-processing tasks.
- **Tests Required**: Unit tests verifying field instantiation, boundary values, and basic coordinate verification.
- **Scientific Assumptions**: 
  - Body structures are represented on a 2D plane using image-space coordinates ($x(t), y(t)$).
  - Joint positions represent image-space coordinate placements only and are completely distinct from physical spatial distances. V0.1 does *not* convert pixels to meters or centimeters.
- **Type**: Deterministic

### TSK-005: Result Model Representation
- **ID**: `TSK-005`
- **Objective**: Implement domain classes `Athlete`, `VideoSession`, `JumpEvent`, and `MetricSuite` as immutable structures.
- **Inputs**: Demographic metadata, event frame indices, derived measurements.
- **Outputs**: Dataclass instances of `Athlete`, `JumpEvent`, and `MetricSuite`.
- **Dependencies**: TSK-001
- **Acceptance Criteria**: 
  - Initializing entities enforces property parameters (e.g., athlete IDs must be strings).
  - Derived metrics such as `flight_time` and `jump_height` in `MetricSuite` must support an explicit "not yet calculated" state (represented as `None` or an explicit Nullable type).
  - Do *not* use `0.0` as an implicit placeholder for uncalculated metrics.
- **Tests Required**: Validation unit tests on object constructor constraints and nullable check validations.
- **Scientific Assumptions**: Derived metric calculations utilize the constant gravity acceleration ($g = 9.80665\ m/s^2$).
- **Type**: Deterministic

### TSK-006: JSON Serialization and Audit Schema
- **ID**: `TSK-006`
- **Objective**: Export the final domain models (`VideoSession`, `JumpEvent`, `MetricSuite`, and `Athlete`) into a standardized JSON report.
- **Inputs**: Persistent domain model entities.
- **Outputs**: Serialized JSON file.
- **Dependencies**: TSK-005
- **Acceptance Criteria**: Generated JSON matches the project's static JSON validation schema.
- **Tests Required**: Schema validation checks and deserialization roundtrip integrity tests.
- **Scientific Assumptions**: Serialization does not alter numerical precision of physical calculations.
- **Type**: Deterministic

---

## 2. CORE TASKS

### TSK-007: MediaPipe Pose Adapter Interface
- **ID**: `TSK-007`
- **Objective**: Wrap the MediaPipe Pose solutions engine to consume a `VideoFrame` and output raw body keypoints.
- **Inputs**: `VideoFrame` image buffer.
- **Outputs**: `PoseLandmarks` and `LandmarkConfidence`.
- **Dependencies**: TSK-003, TSK-004
- **Acceptance Criteria**: MediaPipe processes frames and reliably outputs coordinate locations for ankles, heels, and toes.
- **Tests Required**: Mock-input image unit tests with visible figures to assert correct node indexing.
- **Scientific Assumptions**: MediaPipe tracking keys reliably correspond to anatomically relevant skeletal landmarks in image space.
- **Type**: Deterministic

### TSK-008: Landmark Confidence Gate
- **ID**: `TSK-008`
- **Objective**: Assess tracking confidence and flag frames where essential lower-limb landmarks drop below visibility thresholds.
- **Inputs**: `LandmarkConfidence` scores.
- **Outputs**: Filtering decision boolean and execution warnings.
- **Dependencies**: TSK-004
- **Acceptance Criteria**: Successfully identifies and flags frame coordinates with low confidence values.
- **Tests Required**: Unit tests checking behavior with mock confidence arrays simulating partial visual occlusions.
- **Scientific Assumptions**: MediaPipe's confidence index correlates directly with spatial reliability in the image plane.
- **Type**: Deterministic

### TSK-009: 1D Contact Signal Generation
- **ID**: `TSK-009`
- **Objective**: Extract vertical coordinates of distal joints to construct a single time-series signal representing ground proximity.
- **Inputs**: Stream of `FilteredLandmarks`.
- **Outputs**: `ContactSignal` instance.
- **Dependencies**: TSK-004
- **Acceptance Criteria**: Maps raw coordinates to a 1D vertical displacement vector over the session timeline.
- **Tests Required**: Verify signal vector shapes and values using standard geometric trajectories.
- **Scientific Assumptions**: 
  - Vertical displacement of feet keypoints is a viable kinematic indicator of vertical jump stages.
  - The derived signal uses normalized image-space coordinates ($y(t)$) and does *not* convert pixels to meters or centimeters.
- **Type**: Deterministic

### TSK-010: Flight-Time Calculator
- **ID**: `TSK-010`
- **Objective**: Compute the duration of the jump flight phase in seconds.
- **Inputs**: `JumpEvent` and `VideoSession`.
- **Outputs**: `flightTime` metric.
- **Dependencies**: TSK-005
- **Acceptance Criteria**: Implements $t_{flight} = \frac{\text{landingFrame} - \text{takeoffFrame}}{\text{frameRate}}$ accurately.
- **Tests Required**: Validate calculations with hardcoded index ranges and typical camera framerates (30, 60, 240 fps).
- **Scientific Assumptions**: Frame indices correspond to precise, uniform intervals of time.
- **Type**: Deterministic

### TSK-011: Jump-Height Calculator
- **ID**: `TSK-011`
- **Objective**: Derive vertical jump displacement height from flight time.
- **Inputs**: `flightTime`.
- **Outputs**: `verticalJumpHeight` (meters) within `MetricSuite`.
- **Dependencies**: TSK-010
- **Acceptance Criteria**: Computes height using $h = \frac{1}{8} g t^2_{flight}$.
- **Tests Required**: Compare calculator outputs to manual kinematic equation calculations.
- **Scientific Assumptions**: Landing height of the athlete's center of mass matches takeoff height.
- **Type**: Deterministic

### TSK-012a: Deterministic Video and Data Integrity Quality Gate
- **ID**: `TSK-012a`
- **Objective**: Verify standard data integrity, including frame decodability, frame-rate stability, missing or dropped frames, and metadata consistency.
- **Inputs**: `VideoSession` metadata and frame decoding logs.
- **Outputs**: Quality pass/fail status and integrity warnings.
- **Dependencies**: TSK-003, TSK-005
- **Acceptance Criteria**: Correctly flags missing frames, variable frame rate (VFR) warnings, or corrupted frame buffers.
- **Tests Required**: Inject simulated dropped frames or VFR video data and verify rejection/flagging.
- **Scientific Assumptions**: Flight-time physics requires standard frame-rate temporal uniformity.
- **Type**: Deterministic

### TSK-013: Diagnostic Output Writer
- **ID**: `TSK-013`
- **Objective**: Save trace logging data and export the contact signal series to a CSV file for auditing.
- **Inputs**: `ContactSignal`, `JumpEvent`, and session variables.
- **Outputs**: Diagnostic CSV files.
- **Dependencies**: TSK-009, TSK-005
- **Acceptance Criteria**: Writes correct column headers and matching data rows to disk.
- **Tests Required**: File creation tests and content validation checks.
- **Scientific Assumptions**: Diagnostic exports do not interfere with calculations.
- **Type**: Deterministic

---

## 3. EXPERIMENTAL TASKS

### TSK-012b: Experimental Signal and Event Confidence Quality Gate
- **ID**: `TSK-012b`
- **Objective**: Assess the reliability of the event detection using tracking confidence metrics, signal-to-noise ratio (SNR) of the contact signal, and candidate classification confidence scores.
- **Inputs**: `ContactSignal`, `EventCandidate` confidence scores, and `LandmarkConfidence` logs.
- **Outputs**: Signal quality flags and confidence metrics.
- **Dependencies**: TSK-008, TSK-009, TSK-015, TSK-016
- **Acceptance Criteria**: Flags jumps processed with poor tracking confidence or high tracking noise.
- **Tests Required**: Unit tests verifying failure codes under low tracking confidence or low SNR simulations.
- **Scientific Assumptions**: Signal quality directly influences takeoff and landing frame detection accuracy.
- **Type**: Experimental

### TSK-014: Coordinate Temporal Filtering
- **ID**: `TSK-014`
- **Objective**: Implement smoothing filters (e.g., Savitzky-Golay, moving average) to clean the coordinate trajectories.
- **Inputs**: Raw coordinates series.
- **Outputs**: `FilteredLandmarks`.
- **Dependencies**: TSK-004
- **Acceptance Criteria**: Reduces random tracking noise without introducing phase shift or flattening signal inflection peaks.
- **Tests Required**: Run filtering on a noisy synthetic coordinate wave and assert peak height and inflection frame preservation.
- **Scientific Assumptions**: Tracking noise is high-frequency compared to human athletic movements.
- **Type**: Experimental

### TSK-015: Takeoff Event Classifier
- **ID**: `TSK-015`
- **Objective**: Identify the precise frame index where foot-ground separation occurs.
- **Inputs**: `ContactSignal`.
- **Outputs**: `EventCandidate` (takeoff).
- **Dependencies**: TSK-009
- **Acceptance Criteria**: Correctly locates inflection points signaling vertical upward release in image space.
- **Tests Required**: Run detection algorithms over standard motion curves to ensure inflection frames are flagged.
- **Scientific Assumptions**: Takeoff displays distinct derivative properties in the vertical displacement profile.
- **Type**: Experimental

### TSK-016: Landing Event Classifier
- **ID**: `TSK-016`
- **Objective**: Identify the precise frame index where foot-ground re-contact occurs.
- **Inputs**: `ContactSignal`.
- **Outputs**: `EventCandidate` (landing).
- **Dependencies**: TSK-009
- **Acceptance Criteria**: Correctly locates inflection points signaling vertical downward contact termination in image space.
- **Tests Required**: Run detection algorithms over standard motion curves to ensure landing frames are flagged.
- **Scientific Assumptions**: Landing displays distinct derivative properties in the vertical displacement profile.
- **Type**: Experimental

### TSK-017: Sequence Validation Guard
- **ID**: `TSK-017`
- **Objective**: Validate basic temporal constraints (e.g., takeoff must precede landing, flight time must exceed minimum duration).
- **Inputs**: Takeoff and landing `EventCandidate` indices.
- **Outputs**: Validated index sequence or validation error.
- **Dependencies**: TSK-015, TSK-016
- **Acceptance Criteria**: Rejects chronologically impossible sequences or duration bounds.
- **Tests Required**: Inject invalid sequences and ensure errors are raised.
- **Scientific Assumptions**: A physical vertical jump consists of a single takeoff sequence, followed by a flight phase, followed by a landing sequence.
- **Type**: Experimental

---

## 4. VALIDATION TASKS

### TSK-018: Pipeline Unit Test Suite
- **ID**: `TSK-018`
- **Objective**: Consolidate unit tests across all processing modules, calculators, and serializations.
- **Inputs**: Complete package codebase.
- **Outputs**: Execution validation report.
- **Dependencies**: TSK-001 through TSK-017
- **Acceptance Criteria**: 100% of pipeline math and formatting tests run and pass.
- **Tests Required**: Self-validating suite execution.
- **Scientific Assumptions**: Numerical components are correct when tested in isolation.
- **Type**: Deterministic

### TSK-019: End-to-End Pipeline Integration Test
- **ID**: `TSK-019`
- **Objective**: Execute the complete decoding, tracking, processing, and output pipeline using reference video clips.
- **Inputs**: Sample video files.
- **Outputs**: Valid auditable JSON result files.
- **Dependencies**: TSK-018
- **Acceptance Criteria**: Execution completes from end to end without crashing, writing valid records to disk.
- **Tests Required**: Run integration check on representative 30fps and 60fps files.
- **Scientific Assumptions**: System interaction boundaries remain stable.
- **Type**: Deterministic

### TSK-020: Validation Experiment Benchmarking Harness
- **ID**: `TSK-020`
- **Objective**: Implement a benchmarking module to compare pipeline frame detections against Level 1 ground-truth annotations (high-speed annotation / contact mats) and generate statistics.
- **Inputs**: Directory of validation video files, ground-truth CSV annotation log, pipeline settings.
- **Outputs**: Performance statistics report.
- **Dependencies**: TSK-019
- **Acceptance Criteria**: Runs validation tests across all files and computes error statistics. Prioritizes takeoff frame error, landing frame error, and flight-time error (calculating MAE and RMSE where appropriate). $R^2$ calculation is optional and not mandatory for all metrics.
- **Tests Required**: Feed harness with synthetic event offsets and assert calculated statistics.
- **Scientific Assumptions**: Consensus expert manual annotation represents ground truth.
- **Type**: Deterministic

---

## 5. SPRINT-001 DEFINITION

Sprint-001 establishes the foundational data flow of DunkCoach Vision Lab, validating ingestion, metadata decoding, data models, integrity validation, and serialization outputs before implementing processing algorithms.

### Sprint-001 Task List
*   **TSK-001**: Project Environment and Runtime Setup (Foundation)
*   **TSK-002**: Video Ingestion and Metadata Parsing (Foundation) - *Requires reported FPS as explicit video metadata*
*   **TSK-003**: Video Frame Iterator (Foundation) - *Preserves both frame_index and timestamp in VideoFrame from the container*
*   **TSK-005**: Result Model Representation (Foundation) - *Derived metrics (flight_time, jump_height) must support explicit None/Nullable "not yet calculated" state*
*   **TSK-012a**: Deterministic Video and Data Integrity Quality Gate (Core) - *Verifies framerate, decoding, and indices*
*   **TSK-006**: JSON Serialization and Audit Schema (Foundation) - *Exports data models to JSON*

### Sprint-001 Definition of Done (DoD)
- **Code Standards**: 
  - All written code is strictly typed and conforms to PEP-8 linting standards.
  - All classes and functions include detailed docstrings explaining inputs, outputs, and mathematical formulas.
- **Ingestion & Iteration**:
  - The runtime can load a video file, decode it frame-by-frame, and extract the explicit `frameRate` (FPS) metadata.
  - Frame decoding preserves both `frame_index` and the container's raw `timestamp` as distinct properties without assuming `timestamp = frame_index / FPS`.
- **Integrity Validation**:
  - The pipeline checks frame decodability, frame count alignment, and flags errors if frame-rate metadata is corrupt or variable.
- **Domain Modeling**:
  - The persistent domain objects (`Athlete`, `VideoSession`, `JumpEvent`, `MetricSuite`) instantiate correctly.
  - Derived metrics (`flightTime`, `verticalJumpHeight`) support an explicit nullable `None` (not yet calculated) state and must not default to `0.0`.
- **Serialization Output**:
  - The processed session exports to a valid JSON document matching the project's static validation schema.
- **Testing Integrity**:
  - 100% of the developed code is covered by automated unit tests (via `pytest`).
- **Algorithmic Exclusion**:
  - MediaPipe integration, keypoint tracking, filtering, coordinate normalization, signal extraction, and takeoff/landing classifiers are completely excluded from implementation in this sprint.
