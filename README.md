# DunkCoach Vision Lab

DunkCoach Vision Lab is a research and development codebase focused on utilizing computer vision to perform Countermovement Jump (CMJ) and Squat Jump (SJ) flight-time and jump-height estimation.

## Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -e .[dev]
   ```

3. Run checks:
   ```bash
   black --check src tests
   ruff check src tests
   mypy src tests
   pytest
   ```
