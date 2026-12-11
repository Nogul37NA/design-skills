"""Dong goi moi skill trong skills/ thanh dist/<ten>.zip (duong dan "/" chuan)."""
import pathlib
import zipfile

root = pathlib.Path(__file__).resolve().parent
src, dist = root / "skills", root / "dist"
dist.mkdir(exist_ok=True)
for skill in sorted(p for p in src.iterdir() if p.is_dir()):
    out = dist / f"{skill.name}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(skill.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, f.relative_to(src).as_posix())
    print("Da dong goi:", out)
