"""Pin the Foundation catalogue including the source-checked response area."""
from hashlib import sha256
from pathlib import Path

ASSET_PATH = Path("data/aqagcsebio-assets/AQA_8461_2025_JUNE_1F.json")
ASSET_SHA256 = "fe2d770d362c7594828bd19e6eb699719799a542b4e0af0e7e2ebd1ea1c00ed5"


def verify_foundation_asset(path):
    if sha256(path.read_bytes()).hexdigest() != ASSET_SHA256:
        raise ValueError(f"{path}: the Foundation catalogue differs from the reviewed prompt and response-area control")
