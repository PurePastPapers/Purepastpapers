"""Run the native test preview without restoring a sparse checkout's global report index."""
import json
from subprocess import check_output

from tools.boards import preview


def read_json(path):
    if path == preview.DATA / "reports/index.json" and not path.exists():
        return json.loads(check_output(
            ["git", "show", "HEAD:data/reports/index.json"], cwd=preview.ROOT))
    return read_existing(path)


if __name__ == "__main__":
    read_existing = preview.read
    preview.read = read_json
    preview.main()
