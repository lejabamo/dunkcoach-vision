# Project Charter: DunkCoach Vision Lab

## 1. Vision and Goals
DunkCoach Vision Lab is a research and development initiative focused on utilizing computer vision to perform Countermovement Jump (CMJ) and Squat Jump (SJ) flight-time and jump-height estimation. The primary goal is to provide athletes and coaches with validated jump-height and flight-time metrics derived from standard video inputs using temporal analysis.

## 2. Project Scope
- **In-Scope**:
  - Video decoding and frame-rate handling.
  - Pose landmark extraction (using MediaPipe) as an internal processing model.
  - Tracking vertical landmark trajectories over time to compute landmark displacement signals.
  - Temporal event segmentation (detecting takeoff and landing frames).
  - Calculating flight-time and flight-time-derived vertical jump height ($h = \frac{1}{8} g t_{flight}^2$).
  - Comparing predicted event frames against temporal ground-truth references (e.g., manual high-speed video labeling or contact mats).
- **Out-of-Scope**:
  - Spatial camera calibration (pixel-to-meter homography mapping) in V0.1.
  - 3D reconstruction and multi-camera spatial registration.
  - Force plate and laboratory-grade optoelectronic motion capture (Vicon) integrations in V0.1.
  - Wearable sensors or IMU physical integrations.
  - Complex biomechanics (e.g., joint angles, takeoff velocities, joint forces, joint power profiles).

## 3. High-Level Deliverables
1. **Governance & Documentation**: Guidelines for scientific, engineering, and validation integrity.
2. **Temporal Event Detection Pipeline**: MediaPipe-based landmark analysis pipeline that extracts vertical position signals and classifies takeoff/landing frames.
3. **Flight-Time Calculator**: Module to compute jump flight-time and derived vertical jump height.
4. **Temporal Validation Suite**: Tooling to run accuracy benchmarks comparing predicted takeoff/landing frames against manual high-speed ground-truth annotations.

