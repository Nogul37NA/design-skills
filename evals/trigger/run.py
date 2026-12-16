"""Đo tỉ lệ Claude gọi đúng skill cho từng câu hỏi (chỉ bước chọn skill).

  python3 evals/trigger/run.py --out ket-qua.json [--model sonnet] [-j 8] [--case short-form]
  python3 evals/trigger/run.py --out lan2.json --rerun ket-qua.json --repeat 3   # chỉ chạy lại câu trượt, mỗi câu 3 lần

Mỗi câu chạy `claude -p` một lượt (--max-turns 1) với plugin nạp từ thư mục repo,
rồi đọc lệnh gọi công cụ Skill đầu tiên. Tốn token: mỗi câu là một lần gọi Claude.

Câu có trường "files" (vd. "ảnh này", "logo này") chạy trong thư mục tạm chứa sẵn các tệp mẫu đó
và được tới 4 lượt, để Claude tìm thấy tệp rồi mới chọn skill như khi dùng thật.
Tệp mẫu sinh lúc chạy (ảnh cần Pillow, video cần ffmpeg).
"""
import argparse
import concurrent.futures as cf
import json
import pathlib
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
PREFIX = "design-skill:"


TEXT = {
    ".srt": "1\n00:00:01,000 --> 00:00:03,500\nXin chào các bạn, hôm nay mình giới thiệu\n\n"
            "2\n00:00:03,600 --> 00:00:06,000\nmột món đồ uống mới của quán.\n",
    ".txt": "Trong khi đó, nó là một điều mà chúng ta cần phải thực hiện việc xem xét một cách cẩn thận.\n"
            "Sự phát triển của công ty đã được thực hiện bởi đội ngũ nhân viên.\n",
    ".csv": "nhom,ty_le\nUống trà mỗi ngày,68\nUống cà phê mỗi ngày,54\nUống nước ngọt,21\n",
}


def make_file(path):
    """Sinh một tệp mẫu theo đuôi; trả về False nếu thiếu công cụ để sinh."""
    ext = path.suffix.lower()
    if ext in TEXT:
        path.write_text(TEXT[ext], encoding="utf-8")
    elif ext in (".jpg", ".jpeg", ".png"):
        try:
            from PIL import Image, ImageDraw
        except ImportError:
            return False
        im = Image.new("RGB", (800, 600), (214, 190, 160))
        d = ImageDraw.Draw(im)
        d.ellipse((250, 120, 550, 480), fill=(198, 150, 120))
        d.rectangle((40, 40, 760, 90), fill=(40, 40, 40))
        im.save(path)
    elif ext == ".mp4":
        if not shutil.which("ffmpeg"):
            return False
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=640x360:d=4",
                        "-f", "lavfi", "-i", "sine=f=220:d=4", "-shortest", str(path)], check=True)
    elif ext in (".woff2", ".ttf", ".otf"):
        src = next(ROOT.glob("skills/*/assets/fonts/BeVietnamPro-400-vietnamese.woff2"), None)
        if not src:
            return False
        shutil.copy(src, path.with_suffix(".woff2"))
    else:
        path.write_bytes(b"")
    return True


def run_one(q, model, timeout, turns=1, files=()):
    work = tempfile.mkdtemp(prefix="trigger-")
    try:
        for name in files:
            if not make_file(pathlib.Path(work) / name):
                return {"called": None, "first_tool": None, "cost": 0, "error": f"không sinh được {name}"}
        if files:
            turns = max(turns, 4)
        cmd = ["claude", "-p", q, "--plugin-dir", str(ROOT), "--max-turns", str(turns),
               "--output-format", "stream-json", "--verbose", "--model", model]
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                                 timeout=timeout, cwd=work).stdout
        except subprocess.TimeoutExpired:
            return {"called": None, "first_tool": None, "cost": 0, "error": "timeout"}
    finally:
        shutil.rmtree(work, ignore_errors=True)
    called, first_tool, cost, got_result = None, None, 0.0, False
    for line in out.splitlines():
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "assistant":
            for c in d["message"].get("content", []):
                if c.get("type") == "tool_use":
                    first_tool = first_tool or c.get("name")
                    if c.get("name") == "Skill" and called is None:
                        called = (c.get("input") or {}).get("skill", "")
        elif d.get("type") == "result":
            cost = d.get("total_cost_usd") or 0
            got_result = True
    if not got_result and called is None:
        return {"called": None, "first_tool": first_tool, "cost": cost, "error": "claude không trả kết quả"}
    return {"called": called, "first_tool": first_tool, "cost": cost}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("-j", type=int, default=8)
    ap.add_argument("--case", default="", help="chỉ chạy câu có expect chứa chuỗi này")
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--queries", default=str(pathlib.Path(__file__).parent / "queries.json"))
    ap.add_argument("--turns", type=int, default=1, help="số lượt tối đa; >1 để xem Claude có gọi skill sau khi tìm tệp không")
    ap.add_argument("--repeat", type=int, default=1, help="chạy mỗi câu N lần (giảm sai số ngẫu nhiên)")
    ap.add_argument("--rerun", default="", help="tệp kết quả cũ: chỉ chạy lại các câu trượt trong đó")
    ap.add_argument("--new-since", default="", help="tệp kết quả cũ: chỉ chạy các câu CHƯA có trong đó")
    a = ap.parse_args()
    cases = json.loads(pathlib.Path(a.queries).read_text(encoding="utf-8"))["cases"]
    cases = [c for c in cases if a.case in (c["expect"] or "none")]
    if a.rerun:
        bad = {r["q"] for r in json.loads(pathlib.Path(a.rerun).read_text(encoding="utf-8"))["rows"] if not r["ok"]}
        cases = [c for c in cases if c["q"] in bad]
    if a.new_since:
        seen = {r["q"] for r in json.loads(pathlib.Path(a.new_since).read_text(encoding="utf-8"))["rows"]}
        cases = [c for c in cases if c["q"] not in seen]
    cases = [c for c in cases for _ in range(a.repeat)]
    with cf.ThreadPoolExecutor(a.j) as ex:
        res = list(ex.map(lambda c: run_one(c["q"], a.model, a.timeout, a.turns, c.get("files", ())), cases))
    rows, cost = [], 0.0
    broken = [(c, r) for c, r in zip(cases, res) if r.get("error")]
    for c, r in broken:
        print(f"  ! lượt chạy hỏng ({r['error']}), không tính: {c['q']}")
    for c, r in zip(cases, res):
        if r.get("error"):
            continue
        got = r["called"]
        ours = {d.name for d in (ROOT / "skills").iterdir() if d.is_dir()}
        bare = got[len(PREFIX):] if got and got.startswith(PREFIX) else got
        got_ours = bare if bare in ours else None  # có model gọi tên skill không kèm tiền tố plugin
        if c["expect"] is None:
            ok = got_ours is None
        else:
            ok = got_ours == c["expect"] or got_ours in c.get("accept", [])
        rows.append({**c, **r, "ours": got_ours, "ok": ok})
        cost += r["cost"]
    pos = [r for r in rows if r["expect"]]
    neg = [r for r in rows if not r["expect"]]
    summary = {
        "model": a.model, "turns": a.turns, "cases": len(rows), "luot_hong": len(broken), "cost_usd": round(cost, 2),
        "dung_skill": sum(r["ok"] for r in pos), "tong_co_skill": len(pos),
        "goi_skill_bat_ky_cua_bo": sum(r["ours"] is not None for r in pos),
        "goi_nham_skill_khac": sum(r["ours"] is not None and not r["ok"] for r in pos),
        "cau_am_dung": sum(r["ok"] for r in neg), "tong_cau_am": len(neg),
    }
    pathlib.Path(a.out).write_text(json.dumps({"summary": summary, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    for r in rows:
        if not r["ok"]:
            print(f"  ✗ {r['expect'] or '(không gọi)'} <- {r['ours'] or r['called'] or r['first_tool'] or '-'} | {r['q']}")


if __name__ == "__main__":
    main()
