# Evidence Policy

This document defines the validation hierarchy and criteria used to accept or reject computed physical metrics.

## 1. Evidence Hierarchy
To ensure scientific validity, DunkCoach Vision Lab classifies evidence levels as follows:

| Level | Classification | Description / Verification Source |
| :--- | :--- | :--- |
| **Level 1** | Gold Standard | Direct comparison with synchronized high-speed video manual event labeling (e.g., 240+ fps frame-by-frame double-blind annotation) or validated physical contact mats (jump mats). |
| **Level 2** | Silver Standard | Comparison with standard-speed video manual event annotations (e.g., 60 fps) or commercial phone application logs. |
| **Level 3** | Bronze Standard | Automated temporal event detection algorithms running on standard-speed video feeds (e.g., 30/60 fps). |

## 2. Integrity and Versioning
- **Validation Datasets**: Any dataset used as a validation reference must be documented with the recording hardware used, frame rate, collection protocol, and full raw video files.
- **Immutable Logs**: Validation runs must produce exportable reports that contain the software version, dataset ID, error metrics (temporal frame discrepancies), and raw differences.

