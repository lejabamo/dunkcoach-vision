# ADR 001: MediaPipe for Temporal Flight-Time Extraction

## Status
Accepted

## Context
DunkCoach Vision Lab requires an automated pipeline to estimate Countermovement Jump (CMJ) and Squat Jump (SJ) flight times from standard monocular video feeds. The core challenge is detecting the exact video frame of takeoff (foot-ground separation) and landing (foot-ground re-contact) without relying on expensive hardware like force plates, jump mats, or optoelectronic motion capture systems (e.g., Vicon).

A purely heuristic thresholding approach on the raw image (e.g., background subtraction) is highly brittle to lighting, background clutter, and camera movement. Therefore, a robust representation of the athlete's body kinematics is required. 

However, full 3D spatial reconstruction and rigorous pixel-to-meter calibration introduce significant complexity, assumptions about camera intrinsics, and out-of-scope requirements for V0.1, which focuses exclusively on temporal measurements.

## Decision
We will use **MediaPipe Pose** as the internal computational engine to extract 2D pose landmarks (the `Processing Model`). 

These raw 2D landmarks will be filtered, and the vertical displacement of distal lower-limb landmarks (e.g., ankles, heels, toes) will be processed as a 1D time-series `ContactSignal`. The `ContactSignal` will be analyzed via signal processing techniques (e.g., peak detection, threshold segmentation) to detect takeoff and landing `EventCandidate` frames.

**Key Design Boundary:** MediaPipe's output will *not* be treated as a persistent, spatially calibrated domain entity. It serves strictly as an intermediate signal to identify temporal inflection points. Spatial calibration matrices (homography) and 3D reconstruction pipelines are explicitly excluded from this architecture.

## Rationale
- **Temporal Sufficiency**: Flight time calculation ($t_{flight}$) depends only on identifying the correct frame indices and knowing the video's frame rate. It does not require knowing the absolute spatial coordinates of the athlete in real-world meters.
- **Robustness**: MediaPipe provides robust 2D tracking even under partial occlusion or challenging lighting, which yields a much cleaner temporal signal than bounding box or pixel-differencing methods.
- **Minimalist Engineering**: Processing a 1D time-series contact signal derived from 2D coordinates is computationally inexpensive and highly testable compared to managing 3D spatial projections.
- **Alignment with Constraints**: Avoids the prohibited assumptions of spatial calibration, 3D reconstruction, and force plate dependencies in V0.1.

## Alternatives Rejected
1. **Full 3D Reconstruction (e.g., SMPL, multi-view stereophotogrammetry)**: Rejected because it violates the constraint against 3D reconstruction, requires spatial calibration, and introduces unnecessary complexity for a purely temporal measurement.
2. **Raw Bounding Box Tracking (e.g., YOLO)**: Rejected because the bounding box often encompasses the entire athlete, making it difficult to precisely isolate the moment the foot leaves or touches the ground, leading to high temporal quantization error.
3. **Background Subtraction / Optical Flow**: Rejected due to brittleness against moving cameras, dynamic lighting, and background movement (e.g., other players on the court).

## Consequences
- **Positive**: The pipeline will be lightweight, fast, and testable using standard signal-processing unit tests. It cleanly separates the transient processing model from the persistent domain model.
- **Negative/Risk**: The accuracy of the temporal event detection is heavily dependent on the video's frame rate (temporal quantization limit) and MediaPipe's ability to consistently locate the distal lower limbs near the ground. High-speed video (e.g., 120/240 fps) will be necessary to minimize temporal step-errors.
- **Future Flexibility**: If spatial calibration or joint angle analysis is required in future versions, the architecture cleanly supports adding a parallel spatial pipeline without breaking the temporal CMJ/SJ flight-time calculator.
