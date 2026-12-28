"""Reads the layer count from a GGUF file header without loading the model."""
import struct
from typing import BinaryIO, Optional

_SCALAR_SIZE = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}
_UINT32, _STRING, _ARRAY = 4, 8, 9
_MAX_STRING = 1 << 20


def _read(f: BinaryIO, fmt: str):
    data = f.read(struct.calcsize(fmt))
    return struct.unpack(fmt, data)[0]


def _read_string(f: BinaryIO) -> bytes:
    length = _read(f, "<Q")
    if length > _MAX_STRING:
        raise ValueError("implausible GGUF string length")
    return f.read(length)


def _skip_value(f: BinaryIO, kind: int) -> None:
    if kind == _STRING:
        _read_string(f)
    elif kind == _ARRAY:
        item_kind, count = _read(f, "<I"), _read(f, "<Q")
        if item_kind in _SCALAR_SIZE:
            f.seek(_SCALAR_SIZE[item_kind] * count, 1)
        else:
            for _ in range(count):
                _skip_value(f, item_kind)
    else:
        f.seek(_SCALAR_SIZE[kind], 1)


def layer_count(path: Optional[str]) -> Optional[int]:
    """Number of transformer blocks, or None if the file cannot be read."""
    if not path:
        return None
    try:
        with open(path, "rb") as f:
            if f.read(4) != b"GGUF":
                return None
            f.seek(4 + 8, 1)  # version, tensor count
            for _ in range(_read(f, "<Q")):
                key, kind = _read_string(f), _read(f, "<I")
                if key.endswith(b".block_count") and kind == _UINT32:
                    return _read(f, "<I")
                _skip_value(f, kind)
    except (OSError, struct.error, KeyError, ValueError, RecursionError):
        pass
    return None
