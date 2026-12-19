"""Read-only reproducibility check for the exact UDR77760.bin sample."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

EXPECTED = "5c171fb5c907806a6f7cd5e0c62c817239644a2b3284ebb6ea7064281e0094e1"

def inspect(path):
    data = path.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED:
        raise ValueError("Different firmware revision; fixed offsets are not validated")
    def u32(offset):
        return struct.unpack_from("<I", data, offset)[0]
    def main_va(addr):
        return addr - 0x80000000 + 0x2200
    bounds = [0x800485B8, 0x800485B0, 0x800485A8, 0x8004859C]
    return {
        "sha256": digest,
        "file_bytes": len(data),
        "declared_file_bytes": u32(0x60),
        "header_tag": data[0x20:0x28].decode("ascii"),
        "build_id": data[0x1f00:].split(b"\0", 1)[0].decode("ascii"),
        "boot_reset_vector": hex(u32(0x120)),
        "main_reset_vector": hex(u32(0x2220)),
        "main_payload_length_candidate": u32(0x2100),
        "trailing_zero_bytes": len(data) - len(data.rstrip(b"\0")),
        "capacity_thresholds": [
            {"virtual_address": hex(a), "raw": hex(u32(main_va(a))),
             "decimal_GB_if_KiB": round(u32(main_va(a))*1024/1e9, 6)}
            for a in bounds],
        "resolution_1920x1072_literal_found": b"RESO 1920 1072" in data,
        "note": "Capacity thresholds classify sizes; they do not establish tested compatibility."
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("firmware", type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(args.firmware), indent=2))
