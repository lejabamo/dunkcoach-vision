# Knowledge Architecture

This document defines the organization of scientific references, literature reviews, internal research logs, and experimental evidence.

## 1. Document Structure
All project knowledge is organized under the following schema:
- `docs/sources/`: Literature bibliography, summaries of external academic papers, and temporal/biomechanical flight-time standards.
- `docs/experiments/`: Logged results of internal hardware/software comparisons (e.g., automated event detection vs. manual annotations).
- `docs/hypotheses/`: Scientific and technical hypotheses currently under investigation.

## 2. Citation Protocol
To ensure claims are traceable:
- Every external reference must be assigned a unique ID in the format `[REF-YYYY-SHORTNAME]`.
- Example format for literature records:
  - **ID**: `[REF-1998-HARMAN]`
  - **Title**: *Estimation of Human Vertical Jump Height*
  - **Authors**: Harman, E. A., et al.
  - **Key Claim**: Flight time equations underestimate jump height if landing posture is altered relative to takeoff posture.
- All code comments, validation plans, and hypotheses asserting physical properties must reference these IDs directly.

