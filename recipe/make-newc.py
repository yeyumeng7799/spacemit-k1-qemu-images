#!/usr/bin/env python3
"""Create a newc initramfs containing a BusyBox root and /dev/console."""

import argparse
import os
import stat
from pathlib import Path


def add_entry(stream, name, mode, payload, inode, nlink=1,
              rdev_major=0, rdev_minor=0):
    name_bytes = name.encode("utf-8") + b"\0"
    fields = (
        inode, mode, 0, 0, nlink, 0, len(payload), 0, 0,
        rdev_major, rdev_minor, len(name_bytes), 0,
    )
    header = b"070701" + b"".join(f"{value:08x}".encode("ascii")
                                  for value in fields)
    stream.write(header)
    stream.write(name_bytes)
    stream.write(b"\0" * (-stream.tell() % 4))
    stream.write(payload)
    stream.write(b"\0" * (-stream.tell() % 4))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    entries = sorted(args.root.rglob("*"),
                     key=lambda path: path.relative_to(args.root).as_posix())
    with args.output.open("wb") as output:
        inode = 1
        add_entry(output, ".", stat.S_IFDIR | 0o755, b"", inode, nlink=2)
        inode += 1
        for path in entries:
            relative = path.relative_to(args.root).as_posix()
            metadata = path.lstat()
            mode = metadata.st_mode
            if stat.S_ISDIR(mode):
                payload, nlink = b"", 2
            elif stat.S_ISLNK(mode):
                payload, nlink = os.readlink(path).encode("utf-8"), 1
            elif stat.S_ISREG(mode):
                payload, nlink = path.read_bytes(), 1
            else:
                raise ValueError(f"unsupported initramfs entry: {path}")
            add_entry(output, relative, mode, payload, inode, nlink=nlink)
            inode += 1

        add_entry(output, "dev/console", stat.S_IFCHR | 0o600, b"", inode,
                  rdev_major=5, rdev_minor=1)
        inode += 1
        add_entry(output, "TRAILER!!!", 0, b"", inode)
        output.write(b"\0" * (-output.tell() % 512))


if __name__ == "__main__":
    main()
