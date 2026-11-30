#!/usr/bin/env python3
"""Assemble README.md from README.template.md and the moped STL.

GitHub draws a ```stl block as an interactive 3D viewer and stops rendering a README
at 512,000 bytes. This script drops the STL into the template untouched, writes
README.md, then reads it back from disk and checks two things: the model between the
fences equals the source file byte for byte, and the file is at most MAX_BYTES long.

Usage:
    python3 scripts/build_readme.py                  build README.md
    python3 scripts/build_readme.py --check          verify the README.md on disk, write nothing
    python3 scripts/build_readme.py --stl other.stl  use a different model
"""
import argparse
import hashlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "README.template.md"
README = ROOT / "README.md"
STL = ROOT / "cad" / "moped_github.stl"

PLACEHOLDER = b"{{MOPED_STL}}"
FENCE_OPEN = b"```stl\n"
FENCE = b"```"
MAX_BYTES = 495_000        # our ceiling
GITHUB_LIMIT = 512_000     # where GitHub truncates


def fail(message):
    sys.exit(f"build_readme: {message}")


def assemble(template, stl):
    """Return the README bytes: the template with the placeholder line replaced by the STL."""
    if b"\r" in template:
        fail("README.template.md has CRLF line endings; convert it to LF")
    if template.count(PLACEHOLDER) != 1:
        fail(f"README.template.md must contain {PLACEHOLDER.decode()} exactly once")
    if FENCE_OPEN + PLACEHOLDER + b"\n" + FENCE + b"\n" not in template:
        fail("the placeholder must be the only line inside a ```stl fence")
    if FENCE in stl:
        fail("the STL contains a ``` sequence and would close the fence early")
    if not stl.endswith(b"\n"):
        fail("the STL must end with a newline so the closing fence starts its own line")
    return template.replace(PLACEHOLDER + b"\n", stl)


def embedded(readme):
    """Return everything between the ```stl line and the fence that closes it."""
    if readme.count(FENCE_OPEN) != 1:
        fail("README.md must contain exactly one ```stl block")
    start = readme.index(FENCE_OPEN) + len(FENCE_OPEN)
    return readme[start:readme.index(FENCE, start)]


def verify(readme, stl):
    """Check the assembled bytes. Returns a list of problems, empty when all is well."""
    problems = []
    if len(readme) > MAX_BYTES:
        problems.append(f"README.md is {len(readme):,} bytes, over the {MAX_BYTES:,} ceiling")
    if embedded(readme) != stl:
        problems.append("the embedded STL differs from the source file")
    if PLACEHOLDER in readme:
        problems.append("the placeholder is still in README.md")
    if b"<details" in readme:
        problems.append("README.md contains <details>; the viewer must be visible, not collapsed")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--stl", type=pathlib.Path, default=STL, help="ASCII STL to embed")
    parser.add_argument("--check", action="store_true", help="verify README.md without writing it")
    args = parser.parse_args()

    stl = args.stl.read_bytes()
    expected = assemble(TEMPLATE.read_bytes(), stl)

    if not args.check:
        README.write_bytes(expected)
    if not README.exists():
        fail("README.md does not exist yet; run without --check")

    readme = README.read_bytes()   # always judge what is actually on disk
    problems = verify(readme, stl)
    if readme != expected:
        problems.append("README.md is out of date; rebuild it")
    if problems:
        fail("; ".join(problems))

    digest = hashlib.sha256(stl).hexdigest()
    print(f"README.md      {len(readme):>9,} bytes   limit {MAX_BYTES:,}, GitHub cuts at {GITHUB_LIMIT:,}")
    print(f"  template     {len(expected) - len(stl):>9,} bytes   {len(TEMPLATE.read_bytes().splitlines())} lines")
    print(f"  STL          {len(stl):>9,} bytes   {stl.count(b'facet normal'):,} triangles, byte-for-byte match")
    print(f"  headroom     {MAX_BYTES - len(readme):>9,} bytes")
    print(f"  sha256(STL)  {digest}")


if __name__ == "__main__":
    main()
