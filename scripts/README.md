# NetAssure Scripts

This directory contains utility scripts for database manipulation, platform administration, and demo preparation.

## Available Scripts

### `seed_demo.py`
This script prepares the SQLite database and environment for a clean demonstration.

**Usage:**
```bash
# Execute from the project root using the backend environment
PYTHONPATH=backend ./venv/Scripts/python scripts/seed_demo.py
```

**Actions Performed:**
- Drops all existing audit data, configurations, and unknown syntax candidates.
- Ingests the curated configuration files from `sample_configs/demo/`.
- Extracts unrecognised candidate statements into the Human-in-the-Loop learning queue.
- Safely preserves `learned_pack.yaml` (custom learned mapping rules) unless a hard reset is forced.
- Generates a fresh compliance audit for the newly seeded configurations.
