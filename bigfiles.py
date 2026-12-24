"""List the largest files under a folder."""
import argparse
import os
import sys


def human_size(size):
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.0f} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def find_files(root):
    """Yield (size, path) for each readable file under root."""
    for folder, _, names in os.walk(root):
        for name in names:
            path = os.path.join(folder, name)
            if os.path.islink(path):
                continue
            try:
                yield os.path.getsize(path), path
            except OSError:
                continue


def largest(root, count=10, ext=None):
    files = find_files(root)
    if ext:
        suffix = "." + ext.lower().lstrip(".")
        files = (f for f in files if f[1].lower().endswith(suffix))
    return sorted(files, key=lambda f: (-f[0], f[1]))[:count]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", default=".")
    parser.add_argument("-n", "--count", type=int, default=10)
    parser.add_argument("-e", "--ext", help="only list files with this extension")
    args = parser.parse_args(argv)
    if not os.path.isdir(args.folder):
        parser.error(f"not a folder: {args.folder}")
    for size, path in largest(args.folder, args.count, args.ext):
        print(f"{human_size(size):>10}  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
