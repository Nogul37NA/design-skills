"""bump_version.py - đổi số phiên bản ở mọi nơi cùng lúc (plugin.json + marketplace.json). Chỉ dùng thư viện chuẩn.

    python tools/bump_version.py            # in phiên bản hiện tại
    python tools/bump_version.py 1.2.0      # đặt phiên bản mới
    python tools/bump_version.py minor      # 1.1.0 -> 1.2.0 (cũng nhận: major, patch)

Sau đó ghi mục mới vào CHANGELOG.md rồi commit.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FILES = [ROOT / ".claude-plugin" / "plugin.json", ROOT / ".claude-plugin" / "marketplace.json"]
VER = re.compile(r'("version"\s*:\s*")(\d+\.\d+\.\d+)(")')


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    cur = json.loads(FILES[0].read_text(encoding="utf-8"))["version"]
    if len(sys.argv) < 2:
        print(cur)
        return 0
    arg = sys.argv[1]
    if arg in ("-h", "--help"):
        print(__doc__)
        return 0
    if arg in ("major", "minor", "patch"):
        ma, mi, pa = map(int, cur.split("."))
        new = {"major": f"{ma + 1}.0.0", "minor": f"{ma}.{mi + 1}.0", "patch": f"{ma}.{mi}.{pa + 1}"}[arg]
    elif re.fullmatch(r"\d+\.\d+\.\d+", arg):
        new = arg
    else:
        sys.exit("Cần dạng X.Y.Z hoặc major/ minor/ patch")
    for f in FILES:
        text = f.read_text(encoding="utf-8")
        out, n = VER.subn(lambda m: m.group(1) + new + m.group(3), text)
        if n == 0:
            sys.exit(f"Không thấy \"version\" trong {f}")
        json.loads(out)  # vẫn là JSON hợp lệ
        f.write_text(out, encoding="utf-8")
        print(f"{f.relative_to(ROOT).as_posix()}: {cur} -> {new} ({n} chỗ)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
