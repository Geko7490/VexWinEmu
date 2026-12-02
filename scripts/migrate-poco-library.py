"""Copy VEX imported games, desktop shortcuts and user saves to a new native container over ADB."""
import argparse
from pathlib import PurePosixPath
import shlex
import subprocess
import sys

OLD = "com.winlator"
NEW = "com.winlator.mali.plus"


def command(package, *args):
    return ["adb", "shell", "-T", shlex.join(["run-as", package, *args])]


def run(package, *args):
    return subprocess.check_output(command(package, *args))


def copy_tree(source, target, relative, desktops=False):
    src = str(source / relative)
    # Wine may link Documents to shared Android storage. Leave shared files in place.
    if subprocess.run(command(OLD, "test", "-L", src)).returncode == 0:
        print("Shared link skipped:", relative)
        return
    if subprocess.run(command(OLD, "test", "-d", src)).returncode:
        return
    entries = run(OLD, "find", src, "-type", "f", "-print0").split(b"\0")
    for raw in entries:
        if not raw:
            continue
        path = PurePosixPath(raw.decode())
        rel = path.relative_to(source)
        if desktops and path.suffix.lower() != ".desktop":
            continue
        dest = str(target / rel)
        # Resolve every existing ancestor; refuse Wine symlinks outside this container.
        script = """
set -eu
parent=$(dirname "$2")
ancestor="$parent"
while [ "$ancestor" != "$1" ]; do
    [ ! -L "$ancestor" ] || exit 4
    case "$ancestor/" in "$1/"*) ;; *) exit 4 ;; esac
    ancestor=$(dirname "$ancestor")
done
if [ -e "$2" ] || [ -L "$2" ]; then exit 3; fi
mkdir -p "$parent"
tmp=$(mktemp "$parent/.vex-copy.XXXXXX")
trap 'rm -f "$tmp"' EXIT
cat > "$tmp"
[ "$(wc -c < "$tmp")" -eq "$3" ]
ln "$tmp" "$2"
"""
        size = run(OLD, "stat", "-c", "%s", str(path)).decode().strip()
        with subprocess.Popen(command(OLD, "cat", str(path)), stdout=subprocess.PIPE) as reader:
            result = subprocess.run(command(NEW, "sh", "-c", script, "vex-copy", str(target), dest, size),
                                    stdin=reader.stdout)
            reader.stdout.close()
            status = reader.wait()
        if result.returncode == 3:
            print("Existing file kept:", rel)
        elif result.returncode or status:
            raise RuntimeError(f"Copy interrupted at {rel}. Previous files can be reused on retry.")
        else:
            print(rel)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=int, default=1, help="Legacy container number")
    parser.add_argument("--target", type=int, default=1, help="Native container number")
    args = parser.parse_args()
    if min(args.source, args.target) < 1:
        parser.error("Container numbers start at one")
    source = PurePosixPath(f"files/rootfs/home/xuser-{args.source}/.wine/drive_c")
    target = PurePosixPath(f"files/imagefs/home/xuser-{args.target}/.wine/drive_c")
    for pkg, root in [(OLD, source), (NEW, target)]:
        run(pkg, "test", "-d", str(root))
    copy_tree(source, target, "VexGames")
    for folder in ("Documents", "Saved Games", "AppData/Roaming", "AppData/Local", "AppData/LocalLow"):
        copy_tree(source, target, "users/xuser/" + folder)
    copy_tree(source, target, "users/xuser/Desktop", desktops=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
