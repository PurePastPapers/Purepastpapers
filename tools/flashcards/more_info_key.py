"""Key for a More info note: FNV-1a over the card front's UTF-16 code units (matches js/flashcards/more-info.js)."""


def more_info_key(front: str) -> str:
    h = 0x811C9DC5
    data = front.strip().encode("utf-16-le")
    for i in range(0, len(data), 2):
        h ^= data[i] | (data[i + 1] << 8)
        h = (h * 0x01000193) & 0xFFFFFFFF
    return format(h, "08x")
