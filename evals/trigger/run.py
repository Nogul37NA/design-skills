"""Đo tỉ lệ Claude gọi đúng skill cho từng câu hỏi (chỉ bước chọn skill).

  python3 evals/trigger/run.py --out ket-qua.json [--model sonnet] [-j 8] [--case short-form]
  python3 evals/trigger/run.py --out lan2.json --rerun ket-qua.json --repeat 3   # chỉ chạy lại câu trượt, mỗi câu 3 lần

Mỗi câu chạy `claude -p` một lượt (--max-turns 1) với plugin nạp từ thư mục repo,
rồi đọc lệnh gọi công cụ Skill đầu tiên. Tốn token: mỗi câu là một lần gọi Claude.
"""
import argparse
import concurrent.futures as cf
import json
import pathlib
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
PREFIX = "design-skill:"


def run_one(q, model, timeout):
    cmd = ["claude", "-p", q, "--plugin-dir", str(ROOT), "--max-turns", "1",
           "--output-format", "stream-json", "--verbose", "--model", model]
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                             cwd=tempfile.gettempdir()).stdout
    except subprocess.TimeoutExpired:
        return {"called": None, "first_tool": None, "cost": 0, "error": "timeout"}
    called, first_tool, cost = None, None, 0.0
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
    return {"called": called, "first_tool": first_tool, "cost": cost}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("-j", type=int, default=8)
    ap.add_argument("--case", default="", help="chỉ chạy câu có expect chứa chuỗi này")
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--queries", default=str(pathlib.Path(__file__).parent / "queries.json"))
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
        res = list(ex.map(lambda c: run_one(c["q"], a.model, a.timeout), cases))
    rows, cost = [], 0.0
    for c, r in zip(cases, res):
        got = r["called"]
        got_ours = got[len(PREFIX):] if got and got.startswith(PREFIX) else None
        if c["expect"] is None:
            ok = got_ours is None
        else:
            ok = got_ours == c["expect"] or got_ours in c.get("accept", [])
        rows.append({**c, **r, "ours": got_ours, "ok": ok})
        cost += r["cost"]
    pos = [r for r in rows if r["expect"]]
    neg = [r for r in rows if not r["expect"]]
    summary = {
        "model": a.model, "cases": len(rows), "cost_usd": round(cost, 2),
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
