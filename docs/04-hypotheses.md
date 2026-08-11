# Hypotheses Registry

This registry tracks technical and scientific hypotheses that guide the development of DunkCoach Vision Lab pipelines.

---

## HYP-001: Frame-Rate Temporal Quantization
- **Context**: Flight time ($t_{flight}$) is determined by subtracting takeoff frame index from landing frame index. Standard video cameras (e.g., 30 or 60 fps) have a temporal resolution limit of 33.3ms or 16.7ms, which introduces a mathematical step-error in vertical jump height estimations.
- **Hypothesis**: High-speed video recording (e.g., 240 fps) reduces the temporal quantization error bounds of vertical jump height estimates by a factor of 4 to 8 compared to standard 30/60 fps video feeds.
- **Experiment Plan**: Record identical CMJ/SJ trials simultaneously at 30 fps, 60 fps, and 240 fps. Manually annotate the takeoff and landing events on all three feeds, and evaluate the variance of the derived jump height metrics.
- **Evidence Required**: Level 1 (high-speed manual annotation) comparison showing the statistical bounds of height estimation variance across frame-rate resolutions.
- **Status**: *Draft*

---

## HYP-002: Landing Posture Timing Bias
- **Context**: The basic gravity kinematic equation ($h = \frac{1}{8} g t_{flight}^2$) assumes the athlete's center of mass is at the exact same height at takeoff as it is at landing.
- **Hypothesis**: Landing with bent knees (active hip and knee flexion) prior to landing foot contact artificially inflates the measured flight time, leading to an overestimation of the derived vertical jump height compared to a stiff landing.
- **Experiment Plan**: Conduct trials where the athlete performs CMJ jumps landing with (a) stiff-legged extension and (b) active hip/knee flexion. Annotate foot contact events using Level 1 reference methods (validated jump mats or high-speed video) and compare the calculated jump heights.
- **Evidence Required**: Level 1 data indicating a systematic positive bias in derived jump height when active flexion is present on landing.
- **Status**: *Draft*

