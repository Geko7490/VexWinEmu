#!/usr/bin/env python3
import sys
from zipfile import ZipFile

required = (
    "assets/imagefs.tzst",
    "assets/proton-10-arm64ec.tzst",
    "assets/proton-10-arm64ec_container_pattern.tzst",
    "assets/graphics_driver/wrapper.tzst",
    "assets/graphics_driver/leegao_bcn.tzst",
    "assets/graphics_driver/leegao_bcn_legacy.tzst",
    "lib/arm64-v8a/libwinlator.so",
    "lib/arm64-v8a/libvulkan_renderer.so",
)
with ZipFile(sys.argv[1]) as apk:
    for name in required:
        try:
            info = apk.getinfo(name)
        except KeyError:
            raise SystemExit("Missing native runtime component: " + name)
        if info.file_size < 1024:
            raise SystemExit("Empty/truncated native runtime component: " + name)
        with apk.open(info) as f:
            magic = f.read(4)
        if name.endswith(".so") and magic != b"\x7fELF":
            raise SystemExit("Not an ELF native library: " + name)
        if name.endswith(".tzst") and magic != b"\x28\xb5\x2f\xfd":
            raise SystemExit("Not a Zstandard archive: " + name)
    print("Native runtime package checks passed. ZeroFG is statically linked into libwinlator; device testing is required.")
