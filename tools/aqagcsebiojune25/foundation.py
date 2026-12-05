"""Pin the settled Foundation crop catalogue from the existing review package."""
from hashlib import sha256
from pathlib import Path

ASSET_PATH = Path("data/aqagcsebio-assets/AQA_8461_2025_JUNE_1F.json")
ASSET_SHA256 = "1c7a89316053da0f5c3337996b793f64ba39d01bec1ca0af6116ebe36e537602"


def verify_foundation_asset(path):
    if sha256(path.read_bytes()).hexdigest() != ASSET_SHA256:
        raise ValueError(f"{path}: the Foundation catalogue differs from the reviewed #237 control")
