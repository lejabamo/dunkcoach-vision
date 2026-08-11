---
trigger: always_on
---

# SDD (Scientific Design Document) Workflow

This document defines the process for designing and implementing features that contain scientific, mathematical, or algorithmic components.

## 1. Hypothesis-First Process

Before implementing any new biomechanical feature or tracking algorithm, the developer/agent must:

1. Formulate the core hypothesis (e.g., "Manual labeling of takeoff/landing at 240 fps has a measurement error of less than ±1 frame compared to 30 fps annotation").
2. Document the hypothesis in `docs/04-hypotheses.md`.
3. Reference the validation method described in `docs/05-validation-strategy.md`.

## 2. Writing the SDD

Every major algorithmic change requires a design document addressing:

- **Mathematical Model**: The physics formulas or signal-processing methods (e.g., peak detection, threshold segmentation) to be used.
- **Input/Output Specs**: Precise shapes, data types, and semantic units (e.g., seconds, pixels, frames).
- **Temporal Requirements**: Minimum camera frame rate and synchronization requirements.
- **Limitations**: Known scenarios where the model fails (e.g., severe occlusions, motion blur).

## 3. Design Approval Gate

The agent MUST NOT modify application source code, tests, or task
status after producing an implementation plan or architecture
proposal until explicit human approval is provided.

Approval MUST be explicit and occur after the design has been
presented for review.

The agent MUST NOT infer approval from:

- tool authorization;
- workspace state;
- task availability;
- previous instructions;
- an implementation plan being complete;
- its own assessment that the design is ready;
- previous approval of a different task.

The workflow is strictly:

DESIGN
→ REVIEW
→ EXPLICIT HUMAN APPROVAL
→ IMPLEMENTATION
→ TEST
→ REVIEW
→ ACCEPTANCE

If implementation has already been started without explicit
approval, the agent MUST:

1. stop further implementation;
2. report the violation;
3. leave the existing work unchanged unless explicitly instructed;
4. return to the design/review gate.

The agent MUST NOT mark a task as approved, completed, or accepted
on behalf of the human reviewer.

## 4. Experimentation and Logging

- Every model training, tracking parameter sweep, or filter tuning run must be logged with:
  - Code commit hash.
  - Input dataset identifier/hash.
  - Parameters configuration.
  - Output metrics mapped against ground-truth validation data.
