"""smoke_test.py - chạy thử nhanh mọi script của bộ skill. Chỉ dùng thư viện chuẩn.

    python tools/smoke_test.py          # thoát mã 1 nếu có script hỏng

Mỗi script trong skills/*/scripts/, tools/ và examples/*/ phải:
1. biên dịch được (không lỗi cú pháp);
2. chạy `--help` thành công trong 60 giây khi máy chỉ có numpy + Pillow (thư viện lõi),
   KỂ CẢ khi chưa cài Playwright/ ffmpeg/ Blender: các thư viện nặng đó phải được nạp muộn,
   khi thật sự cần, và báo cách cài thay vì văng lỗi.
Script chạy bên trong Blender (có `import bpy`) và script trong examples/ chỉ được kiểm bước 1.
"""
import os
import pathlib
import py_compile
import re
import subprocess
import sys
import tempfile

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parent.parent
SELF = pathlib.Path(__file__).resolve()


def main():
    scripts = sorted(ROOT.glob("skills/*/scripts/*.py")) + sorted(ROOT.glob("tools/*.py"))
    examples = sorted(ROOT.glob("examples/*/*.py"))
    fails, ran, compiled_only = [], 0, 0
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    with tempfile.TemporaryDirectory() as tmp:
        for f in scripts + examples:
            rel = f.relative_to(ROOT).as_posix()
            try:
                py_compile.compile(str(f), cfile=os.path.join(tmp, "x.pyc"), doraise=True)
            except py_compile.PyCompileError as e:
                fails.append(f"{rel}: lỗi cú pháp\n{e.msg}")
                continue
            text = f.read_text(encoding="utf-8")
            if f in examples or f.resolve() == SELF or re.search(r"^\s*import bpy", text, re.M):
                compiled_only += 1
                continue
            try:
                r = subprocess.run([sys.executable, str(f), "--help"], cwd=tmp, env=env,
                                   capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
            except subprocess.TimeoutExpired:
                fails.append(f"{rel}: `--help` treo quá 60 giây")
                continue
            ran += 1
            if r.returncode != 0:
                tail = "\n".join((r.stderr or r.stdout).strip().splitlines()[-4:])
                fails.append(f"{rel}: `--help` thoát mã {r.returncode}\n    {tail}")
    for x in fails:
        print("❌", x)
    print(f"\n{ran} script chạy --help · {compiled_only} chỉ biên dịch · {len(fails)} hỏng")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
