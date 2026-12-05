"""Serve the combined local review with the verified Foundation control mounted separately."""
import argparse
from pathlib import Path
import sys

from tools.boards import preview

from .foundation import ASSET_PATH, verify_foundation_asset


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--foundation-assets", required=True, type=Path)
    parser.add_argument("--port", type=int, default=5194)
    args = parser.parse_args()
    asset = args.foundation_assets.resolve()
    verify_foundation_asset(asset)
    read_fragments = preview.add_fragments

    def mount_control(overrides, fragments):
        rewritten, mounts = read_fragments(overrides, fragments)
        mounts[ASSET_PATH.as_posix()] = asset
        return rewritten, mounts

    preview.add_fragments = mount_control
    fragment = Path("data/imports/aqa-biology-8461-june-2025-series-review/data/imports/aqagcsebio")
    sys.argv = ["preview", "--fragments", str(fragment), "--port", str(args.port)]
    preview.main()
