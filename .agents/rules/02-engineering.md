# Engineering Rules

This document outlines the operational engineering practices for the DunkCoach Vision Lab codebase.

## 1. Code Standards
- **Typing and Documentation**: All code must be strictly typed and include docstrings detailing inputs, outputs, mathematical formulations, and assumptions.
- **Maintainability**: Avoid monolithic scripts. Separate video decoding, pose/keypoint preprocessing, contact signal calculation, event-candidate detection, and flight-time reporting into modular components.

## 2. Configuration and Parameters
- **No Hardcoded Magic Numbers**: Thresholds, filter coefficients, and physical constants must be configured via external files (e.g., YAML/JSON) rather than hardcoded in the codebase.
- **Justification**: Any default configuration value must be documented with the physical or empirical reason for its selection.

## 3. Pipeline Integrity
- **Deterministic Processing**: Ensure all frame-processing pipelines are deterministic. If stochastic methods are used, random seeds must be exposed as configurable inputs.
- **Fail Fast**: Pipelines must validate input structures (e.g., video resolution, frame rate) before starting computation to prevent silent failures.

## 4. Testing Requirements
- **Unit Testing**: Every mathematical transformation, signal filter, and event classifier must have dedicated unit tests verifying edge cases.
- **Regression Testing**: Maintain a suite of synthetic data inputs to verify that pipeline changes do not alter calculated physics metrics.

