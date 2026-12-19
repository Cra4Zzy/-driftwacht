"""Regenerate all eight ships, optionally selecting hulls after --."""
from pathlib import Path
exec(Path('build-interceptors.py').read_text())
