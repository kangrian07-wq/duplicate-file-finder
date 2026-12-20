#!/usr/bin/env python3
"""Find duplicate files by content, without deleting anything.

Files are first grouped by size (cheap), then only same-size files are
hashed with SHA-256, so scanning a large folder stays fast. The report
shows each duplicate group and how much space the extra copies waste.
This tool is read-only by design: it never deletes or moves files.
Standard library only.
"""
import argparse, hashlib, json, os, sys
from collections import defaultdict

def hash_file(path, chunk=1024 * 1024):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            data = f.read(chunk)
            if not data:
                break
            h.update(data)
    return h.hexdigest()

def iter_files(roots, min_size=1, follow_symlinks=False):
    for root in roots:
        if os.path.isfile(root):
            if os.path.getsize(root) >= min_size:
                yield root
            continue
        for dirpath, dirnames, filenames in os.walk(root, followlinks=follow_symlinks):
            dirnames.sort()
            for name in sorted(filenames):
                path = os.path.join(dirpath, name)
                try:
                    if not follow_symlinks and os.path.islink(path):
                        continue
                    if os.path.getsize(path) >= min_size:
                        yield path
                except OSError:
                    continue

def find_duplicates(roots, min_size=1, follow_symlinks=False):
    by_size = defaultdict(list)
    for path in iter_files(roots, min_size, follow_symlinks):
        try:
            by_size[os.path.getsize(path)].append(path)
        except OSError:
            continue
    groups = []
    for size, paths in by_size.items():
        if len(paths) < 2:
            continue
        by_hash = defaultdict(list)
        for path in paths:
            try:
                by_hash[hash_file(path)].append(path)
            except OSError:
                continue
        for digest, dupes in by_hash.items():
            if len(dupes) > 1:
                groups.append({"sha256": digest, "size": size,
                               "files": sorted(dupes),
                               "wasted_bytes": size * (len(dupes) - 1)})
    groups.sort(key=lambda g: -g["wasted_bytes"])
    return groups

def human(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}" if unit != "B" else f"{n} B"
        n /= 1024

def main(argv=None):
    p = argparse.ArgumentParser(description="Find duplicate files by SHA-256. Read-only.")
    p.add_argument("paths", nargs="+", help="folders or files to scan")
    p.add_argument("--min-size", type=int, default=1, help="ignore files smaller than N bytes")
    p.add_argument("--json", action="store_true", help="print JSON instead of text")
    a = p.parse_args(argv)
    groups = find_duplicates(a.paths, a.min_size)
    total_wasted = sum(g["wasted_bytes"] for g in groups)
    if a.json:
        print(json.dumps({"groups": groups, "total_wasted_bytes": total_wasted}, indent=2))
    elif not groups:
        print("No duplicates found.")
    else:
        for g in groups:
            print(f"{len(g['files'])} copies x {human(g['size'])} "
                  f"(wasted {human(g['wasted_bytes'])})  sha256:{g['sha256'][:12]}...")
            for f in g["files"]:
                print(f"  {f}")
        print(f"\n{len(groups)} duplicate group(s), {human(total_wasted)} wasted. "
              "Nothing was deleted.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
