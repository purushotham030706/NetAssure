"""Root workspace smoke test for NetAssure Phase 1 foundation."""

import sys
from pathlib import Path

# Add backend directory to path
backend_path = Path(__file__).resolve().parent.parent / "backend"
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from app.main import app
from app.parsers.indent_cli import IndentCliParser


def test_root_smoke():
    """Verify backend app and parser are importable and functional from root."""
    assert app.title == "NetAssure"
    parser = IndentCliParser()
    stmts = parser.parse("hostname Test\n")
    assert len(stmts) == 1
    assert stmts[0].raw == "hostname Test"
