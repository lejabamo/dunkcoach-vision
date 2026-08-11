# Scientific Integrity Rules

This document governs the representation of scientific claims and physical calculations in DunkCoach Vision Lab.

## 1. Claim Classification
- Every physical assertion must be explicitly categorized into one of:
  - **Evidence**: Grounded in peer-reviewed scientific studies or validated internally against temporal gold-standard references (e.g., high-speed video manual event labeling or validated jump mats).
  - **Engineering Decisions**: Chosen for computational performance, stability, or implementation constraints, rather than biological accuracy.
  - **Hypotheses**: Theoretical assertions that require empirical testing and validation.
  - **Experiments**: Structured procedures designed to test specific hypotheses.

## 2. Traceability and Citations
- Do not cite scientific claims without providing a traceable link to an entry in `docs/01-knowledge-architecture.md` or a primary literature source.
- Code comments that implement specific biomechanical equations must include a citation key matching the project's knowledge database.

## 3. Error and Uncertainty Representation
- Physical metrics (e.g., jump height) must not be reported as absolute single values without acknowledging measurement error.
- All calculated metrics must eventually include an estimation of confidence intervals or bounds derived from camera frame rate and temporal event detection uncertainty (e.g., frame-rate quantization error and landmark confidence estimates).

## 4. No Arbitrary Thresholds
- Do not define arbitrary accuracy thresholds (e.g., "the pipeline must achieve 99% accuracy") without specifying the physical source, validation dataset, and ground-truth measurement system used to verify that target.

