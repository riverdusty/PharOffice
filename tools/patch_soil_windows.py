#!/usr/bin/env python3
"""Windows durability fix for Soil's BinaryFileStream fsync extensions.

The fork binds the POSIX symbols fileno/fsync/fdatasync, but Windows msvcrt.dll
exports _fileno and _commit (there is no fsync/fdatasync). Re-bind to those.
Only rebinds on a Win32 image so it stays a no-op elsewhere.
"""
from genie import G

g = G()

is_win = g.ev("Smalltalk os isWindows").get("result")
print("isWindows:", is_win)

if is_win:
    g.method("BinaryFileStream",
             "fileno: stream\n\t^ self ffiCall: #(int _fileno(void *stream)) module: LibC")
    g.method("BinaryFileStream",
             "fsync: fd\n\t^ self ffiCall: #(int _commit(int fd)) module: LibC")
    g.method("BinaryFileStream",
             "fdatasync: fd\n\t^ self ffiCall: #(int _commit(int fd)) module: LibC")
g.report()
