"""Offline experiments on synthetic queries only."""

from pathlib import Path

# Keep historic pilot and expanded-corpus release files immutable on reruns.
REPLAY = Path(".local/replay")
