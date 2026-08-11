# Validation Strategy

This document details the strategy for verifying the scientific validity of DunkCoach Vision Lab metric calculations.

## 1. Temporal Verification
Before flight-time calculations are validated, the temporal data integrity must be verified:
- **Temporal Calibration**: Verify video frame rate consistency, frame timestamp linearity, and identify any dropped frames or variable frame rate issues in the video file.

## 2. Metric Verification Protocols
Calculated metrics must be verified using the following steps:
1. **Temporal Labeling Accuracy**: Measure the deviation (in frame counts and milliseconds) of automated takeoff and landing frame predictions against manual consensus human annotations (Level 1 temporal reference).
2. **Flight-Time Precision**: Compare calculated flight times and derived vertical jump heights against Level 1 references (e.g., validated physical contact mats or high-speed video annotations).
3. **Statistical Indicators**: Calculate the following indicators for the calculated flight times and derived heights:
   - **Mean Absolute Error (MAE)**
   - **Root Mean Square Error (RMSE)**
   - **Coefficient of Determination ($R^2$)**
   - **Bland-Altman Bias Limits**

## 3. Ground-Truth Reference Status
- Validation studies are currently planned. Target thresholds for MAE and RMSE will be established after completing the initial baseline experiment (refer to `docs/03-evidence-policy.md` for standards).

