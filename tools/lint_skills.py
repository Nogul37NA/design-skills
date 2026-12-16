"""lint_skills.py - soát cấu trúc bộ skill trước khi phát hành. Chỉ dùng thư viện chuẩn.

    python tools/lint_skills.py          # in lỗi (❌) và góp ý (⚠️); thoát mã 1 nếu có lỗi

Kiểm:
- mỗi skills/<tên>/ có SKILL.md, frontmatter có `name` trùng tên thư mục và `description`
- độ dài description: lỗi nếu > 1024 ký tự (giới hạn của Claude), góp ý nếu > 400 (tốn token mỗi phiên)
- đường dẫn `references/…`, `scripts/…`, `assets/…` nhắc trong SKILL.md và references/*.md phải tồn tại
  (cả dạng `<skill khác>/references/…`)
- tệp trong references/ không được bỏ quên: phải được nhắc ít nhất một lần
- số phiên bản trong .claude-plugin/plugin.json và marketplace.json phải khớp nhau
"""
import json
import pathlib
import re
import sys

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
DESC_MAX, DESC_WARN = 1024, 400
PATH_RE = re.compile(r"(?<![\w/.-])(?:([a-z0-9][a-z0-9-]*)/)?((?:references|scripts|assets)/[\w./-]*[\w-])")


def frontmatter(text):
    m = re.match(r"^---\r?\n(.*?)\r?\n---\r?\n", text, re.S)
    if not m:
        return None
    out = {}
    for line in m.group(1).splitlines():
        k, sep, v = line.partition(":")
        if sep and not line.startswith((" ", "\t")):
            v = v.strip()
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                v = v[1:-1]
            out[k.strip()] = v
    return out


def check_paths(src, skill, text, errors, mentioned):
    names = {p.name for p in SKILLS.iterdir() if p.is_dir()}
    for m in PATH_RE.finditer(text):
        owner, rel = m.group(1), m.group(2)
        rel = rel.rstrip(".")
        if owner and owner not in names:
            continue  # vd. "output/scripts/..." hay đường dẫn của người dùng
        base = SKILLS / (owner or skill.name)
        target = base / rel
        mentioned.add(target.resolve())
        if not target.exists() and not any(base.glob(rel + "*")):
            errors.append(f"{src.relative_to(ROOT).as_posix()}: nhắc tới `{(owner + '/') if owner else ''}{rel}` nhưng không có tệp này")


def main():
    errors, warns = [], []
    mentioned = set()
    skills = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    for skill in skills:
        sk = skill / "SKILL.md"
        if not sk.exists():
            errors.append(f"skills/{skill.name}: thiếu SKILL.md")
            continue
        text = sk.read_text(encoding="utf-8")
        fm = frontmatter(text)
        if fm is None:
            errors.append(f"skills/{skill.name}/SKILL.md: thiếu frontmatter (--- name/description ---)")
            continue
        if fm.get("name") != skill.name:
            errors.append(f"skills/{skill.name}/SKILL.md: name '{fm.get('name')}' khác tên thư mục")
        desc = fm.get("description", "")
        if not desc:
            errors.append(f"skills/{skill.name}/SKILL.md: thiếu description")
        elif len(desc) > DESC_MAX:
            errors.append(f"skills/{skill.name}/SKILL.md: description {len(desc)} ký tự > {DESC_MAX}")
        elif len(desc) > DESC_WARN:
            warns.append(f"skills/{skill.name}/SKILL.md: description {len(desc)} ký tự (nên ≤ {DESC_WARN})")
        lines = text.count("\n") + 1
        if lines > 500:
            warns.append(f"skills/{skill.name}/SKILL.md: {lines} dòng (nên ≤ 500, chuyển bớt sang references/)")
        check_paths(sk, skill, text, errors, mentioned)
        for ref in sorted((skill / "references").glob("*.md")):
            check_paths(ref, skill, ref.read_text(encoding="utf-8"), errors, mentioned)

    for skill in skills:
        for ref in sorted((skill / "references").glob("*")):
            if ref.is_file() and ref.resolve() not in mentioned:
                warns.append(f"skills/{skill.name}/references/{ref.name}: không được nhắc ở đâu (Claude sẽ không biết đọc)")

    plugin = ROOT / ".claude-plugin" / "plugin.json"
    market = ROOT / ".claude-plugin" / "marketplace.json"
    if plugin.exists() and market.exists():
        pv = json.loads(plugin.read_text(encoding="utf-8")).get("version")
        mv = {p.get("name"): p.get("version") for p in json.loads(market.read_text(encoding="utf-8")).get("plugins", [])}
        for name, v in mv.items():
            if v != pv:
                errors.append(f".claude-plugin: marketplace.json ghi {name} {v}, plugin.json ghi {pv}")

    for w in warns:
        print("⚠️ ", w)
    for e in errors:
        print("❌", e)
    print(f"\n{len(skills)} skill · {len(errors)} lỗi · {len(warns)} góp ý")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
