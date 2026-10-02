import os
import sqlite3
import pytest
import shutil
import sys
from unittest.mock import patch, MagicMock

# Dynamically import the script since it's not a module
import importlib.util
spec = importlib.util.spec_from_file_location("seed_demo", "scripts/seed_demo.py")
seed_demo = importlib.util.module_from_spec(spec)
sys.modules["seed_demo"] = seed_demo
spec.loader.exec_module(seed_demo)

def test_safe_demo_reset_preserves_learned(tmp_path, monkeypatch):
    """Normal demo reset should not touch learned packs."""
    # Setup isolated environment
    fake_db = tmp_path / "netassure.db"
    fake_demo_dir = tmp_path / "demo"
    fake_learned_dir = tmp_path / "learned"
    
    # Pre-create learned directory and a fake pack
    fake_learned_dir.mkdir(parents=True)
    fake_pack = fake_learned_dir / "my_learned.yaml"
    fake_pack.write_text("rules: []")
    
    # Pre-create database
    conn = sqlite3.connect(fake_db)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE audit_runs (id TEXT);")
    cursor.execute("INSERT INTO audit_runs VALUES ('test1');")
    conn.commit()
    conn.close()
    
    monkeypatch.setattr(seed_demo, "DB_PATH", str(fake_db))
    monkeypatch.setattr(seed_demo, "DEMO_DIR", str(fake_demo_dir))
    
    # Mock shutil.rmtree to intercept destructive calls
    mock_rmtree = MagicMock()
    monkeypatch.setattr("shutil.rmtree", mock_rmtree)
    
    # Also patch the learned_dir literal in the function
    # The function uses a hardcoded literal "backend/app/packs/learned"
    # We will replace it at the function execution via monkeypatching os.path.exists for checking learned
    
    original_exists = os.path.exists
    original_makedirs = os.makedirs
    
    def mocked_exists(path):
        if str(path).endswith("backend\\app\\packs\\learned") or str(path).endswith("backend/app/packs/learned"):
            return original_exists(fake_learned_dir)
        return original_exists(path)
        
    def mocked_makedirs(path, exist_ok=True):
        if str(path).endswith("backend\\app\\packs\\learned") or str(path).endswith("backend/app/packs/learned"):
            return original_makedirs(fake_learned_dir, exist_ok=exist_ok)
        return original_makedirs(path, exist_ok=exist_ok)
        
    monkeypatch.setattr(os.path, "exists", mocked_exists)
    monkeypatch.setattr(os, "makedirs", mocked_makedirs)

    # 1. Normal safe reset
    seed_demo.reset_and_seed(reset_learned=False)
    
    # Verify DB was wiped
    conn = sqlite3.connect(fake_db)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM audit_runs;")
    assert cursor.fetchone()[0] == 0
    conn.close()
    
    # Verify learned packs NOT deleted
    mock_rmtree.assert_not_called()
    assert fake_pack.exists()
    
    # 2. Destructive reset
    seed_demo.reset_and_seed(reset_learned=True)
    
    # Verify learned packs were targeted for deletion
    mock_rmtree.assert_called_once()
