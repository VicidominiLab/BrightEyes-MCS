"""Compare real worker output and GUI register preparation with the original code."""

import os
from pathlib import Path
import subprocess
import sys


def test_spawned_recordings_and_gui_registers_match_original_checkpoint(tmp_path):
    root = Path(__file__).resolve().parents[1]
    environment = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    result = subprocess.run(
        [
            sys.executable,
            str(root / "scripts/verify_cleanup_h5.py"),
            "--package-root",
            str(root),
            "--output",
            str(tmp_path / "recordings"),
            "--compare",
            str(root / "test/fixtures/cleanup_h5_reference.json"),
        ],
        cwd=root,
        env=environment,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr
