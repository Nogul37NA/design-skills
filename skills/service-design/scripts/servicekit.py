# -*- coding: utf-8 -*-
"""servicekit.py - soát và vẽ bản đồ hành trình khách hàng + service blueprint từ một tệp JSON. Chỉ dùng thư viện chuẩn.

  py servicekit.py check service.json
  py servicekit.py build service.json --out out [--view blueprint|journey|both]
      -> blueprint.svg, journey.svg, steps.csv, opportunities.md

Các ngưỡng là quy tắc kinh nghiệm. Bản đồ chỉ đúng bằng dữ liệu nghiên cứu đưa vào - script không biết điều đó.
"""
import argparse
import csv
import json
import sys
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

LANES = ["evidence", "frontstage", "backstage", "support"]
LANE_VI = {"evidence": "Bằng chứng hữu hình", "customer": "Hành động của khách", "frontstage": "Tiền sảnh (khách thấy)",
           "backstage": "Hậu trường", "support": "Quy trình hỗ trợ", "time": "Thời gian", "emotion": "Cảm xúc",
           "pain": "Điểm đau", "opportunity": "Cơ hội", "touch": "Kênh/ điểm chạm", "thinking": "Khách nghĩ gì"}
FILL = {"evidence": "#F3F0E8", "customer": "#DCE9F7", "frontstage": "#DDF1E4", "backstage": "#FBEBCF", "support": "#ECE6F6",
        "pain": "#FBE0DC", "opportunity": "#E3F3D6", "touch": "#F3F0E8", "thinking": "#FFFFFF"}
EMO_COL = {-2: "#C0392B", -1: "#E08A3C", 0: "#8A8F98", 1: "#5BA567", 2: "#1F8A4C"}


def vn(x, nd=1):
    s = f"{x:,.{nd}f}".replace(",", "\x00").replace(".", ",").replace("\x00", ".")
    if "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


def dur(m):
    m = float(m)
    if m >= 1440:
        return f"{vn(m / 1440)} ngày"
    if m >= 60:
        return f"{vn(m / 60)} giờ"
    return f"{vn(m)} phút"


class Rep:
    def __init__(self):
        self.i, self.w, self.e = [], [], []

    def show(self):
        for tag, lst in (("THÔNG TIN", self.i), ("CẢNH BÁO", self.w), ("LỖI", self.e)):
            seen = set()
            for m in lst:
                if m not in seen:
                    seen.add(m)
                    print(f"{tag} {m}")
        if not self.w and not self.e:
            print("Không có cảnh báo theo các quy tắc đã kiểm.")
        return 1 if self.e else 0


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        sys.exit(f"LỖI không thấy tệp: {path}")
    except json.JSONDecodeError as ex:
        sys.exit(f"LỖI JSON hỏng ở {path}: {ex}")


def nfc(s):
    return unicodedata.normalize("NFC", str(s))


def aslist(v):
    if v is None or v == "":
        return []
    return [nfc(x) for x in v] if isinstance(v, list) else [nfc(v)]


def norm(sv, r):
    """Trả về danh sách bước phẳng, mỗi bước có khoá _phase."""
    steps = []
    phases = sv.get("phases") or []
    if not phases:
        r.e.append("thiếu phases (các giai đoạn, mỗi giai đoạn có steps)")
    for pi, ph in enumerate(phases):
        pn = nfc(ph.get("name") or f"Giai đoạn {pi + 1}")
        if not ph.get("steps"):
            r.w.append(f"giai đoạn '{pn}' chưa có bước nào")
        for st in ph.get("steps") or []:
            st["_phase"] = pn
            st["_n"] = len(steps) + 1
            st["customer"] = nfc(st.get("customer", "")).strip()
            for k in LANES:
                st[k] = aslist(st.get(k))
            for k in ("pain", "opportunity", "thinking", "channel", "fail", "recovery", "metric"):
                st[k] = nfc(st.get(k, "") or "").strip()
            for k in ("time_min", "wait_min"):
                try:
                    st[k] = float(st.get(k) or 0)
                    if st[k] < 0:
                        raise ValueError
                except (TypeError, ValueError):
                    r.e.append(f"bước {st['_n']}: {k} phải là số phút >= 0")
                    st[k] = 0.0
            em = st.get("emotion")
            if em is not None:
                try:
                    em = float(em)
                    if not -2 <= em <= 2:
                        raise ValueError
                except (TypeError, ValueError):
                    r.e.append(f"bước {st['_n']}: emotion phải từ -2 (rất tệ) tới 2 (rất tốt)")
                    em = None
            st["emotion"] = em
            steps.append(st)
    return steps


def actor(s):
    return s.split(":", 1)[0].strip().lower() if ":" in s else ""


def check(sv, steps, r):
    lab = lambda s: f"bước {s['_n']} ({s['customer'][:32] or '?'})"
    if not sv.get("persona"):
        r.w.append("thiếu persona - bản đồ phải là hành trình của MỘT nhóm khách cụ thể, không phải khách trung bình")
    if not sv.get("scenario"):
        r.w.append("thiếu scenario - khách đang cố làm việc gì, trong hoàn cảnh nào")
    if not sv.get("source"):
        r.i.append("chưa ghi source - bản đồ dựa trên nghiên cứu nào (phỏng vấn, quan sát, số liệu) hay mới là giả định? Ghi rõ để người đọc biết mức tin cậy")
    n = len(steps)
    if not n:
        return
    if n < 4:
        r.w.append(f"chỉ {n} bước - quá thô để thấy vấn đề; tách nhỏ theo từng việc khách làm")
    elif n > 20:
        r.w.append(f"{n} bước (> 20) - khó đọc trên một bản; tách theo giai đoạn hoặc gộp bước vụn")
    if len(sv.get("phases") or []) < 3:
        r.i.append("dưới 3 giai đoạn - hành trình thường có trước (biết tới, cân nhắc), trong và sau khi dùng dịch vụ; phần trước/ sau hay bị bỏ quên")
    has_emo = [s for s in steps if s["emotion"] is not None]
    for s in steps:
        if not s["customer"]:
            r.e.append(f"bước {s['_n']}: thiếu customer (việc khách làm) - blueprint dựng quanh hành động của khách")
        for k in LANES + ["customer", "pain", "opportunity"]:
            for t in ([s[k]] if isinstance(s[k], str) else s[k]):
                if len(t) > 90:
                    r.i.append(f"{lab(s)}: ô {k} dài {len(t)} ký tự - rút còn một ý ngắn")
        if not s["evidence"] and (s["frontstage"] or s["channel"]):
            r.i.append(f"{lab(s)}: chưa có evidence - khách thấy, cầm, nhận được gì ở bước này (tin nhắn, biển, phiếu, màn hình)?")
        if s["frontstage"] and not s["backstage"] and not s["support"]:
            r.i.append(f"{lab(s)}: có tiền sảnh nhưng trống hậu trường và hỗ trợ - việc gì, hệ thống nào phải chạy để nhân viên làm được điều đó?")
        if not s["frontstage"] and not s["backstage"] and not s["support"] and not s["evidence"]:
            r.i.append(f"{lab(s)}: không có gì từ phía tổ chức - khách tự xoay xở thật, hay còn thiếu thông tin?")
        if s["emotion"] is not None and s["emotion"] <= -1 and not s["pain"]:
            r.w.append(f"{lab(s)}: cảm xúc {vn(s['emotion'])} nhưng chưa ghi pain - điều gì làm khách khó chịu?")
        if s["pain"] and not s["opportunity"]:
            r.i.append(f"{lab(s)}: có điểm đau nhưng chưa có opportunity")
        if s["fail"] and not s["recovery"]:
            r.w.append(f"{lab(s)}: có điểm dễ hỏng (fail) nhưng chưa có recovery - khi hỏng thì ai làm gì, khách được báo thế nào?")
        if s["wait_min"] >= 10 and not s["evidence"] and not s["frontstage"]:
            r.w.append(f"{lab(s)}: khách chờ {dur(s['wait_min'])} mà không có gì cho biết đang tới đâu - thêm thông báo, ước lượng thời gian, việc để làm")
    if not any(s["backstage"] or s["support"] for s in steps):
        r.w.append("toàn bộ bản đồ chưa có hậu trường/ hỗ trợ - đây mới là hành trình khách, chưa phải blueprint")
    if not any(s["fail"] for s in steps):
        r.i.append("chưa đánh dấu điểm dễ hỏng nào (fail) - dịch vụ nào cũng có chỗ hay trục trặc; ghi ra để thiết kế cách cứu")
    if not any(s["metric"] for s in steps) and not sv.get("metrics"):
        r.i.append("chưa có chỉ số nào (metric) - sẽ biết dịch vụ tốt lên bằng cách đo gì?")
    # cảm xúc
    if not has_emo:
        r.i.append("chưa chấm emotion cho bước nào - đường cảm xúc cho thấy nên sửa ở đâu trước")
    elif len(has_emo) >= 3:
        em = [s["emotion"] for s in has_emo]
        avg = sum(em) / len(em)
        last = has_emo[-1]
        if last["emotion"] == min(em) and last["emotion"] < 0:
            r.w.append(f"điểm thấp nhất nằm ở bước cuối ({last['customer'][:32]}) - người ta nhớ đỉnh và kết thúc; sửa đoạn kết trước")
        elif last["emotion"] < avg and last["emotion"] <= 0:
            r.w.append(f"kết thúc ({last['customer'][:32]}) thấp hơn trung bình cả hành trình - đoạn kết quyết định ấn tượng để lại")
        if max(em) < 1:
            r.i.append("không bước nào có cảm xúc tích cực rõ (>= 1) - dịch vụ chỉ 'không tệ'; tìm một khoảnh khắc đáng nhớ để đầu tư")
        if len(set(em)) == 1:
            r.w.append("mọi bước cùng một mức cảm xúc - nhiều khả năng là đoán; quay lại dữ liệu phỏng vấn/ quan sát")
    # thời gian
    act = sum(s["time_min"] for s in steps)
    wait = sum(s["wait_min"] for s in steps)
    if act + wait > 0 and wait / (act + wait) > 0.5 and wait >= 10:
        worst = max(steps, key=lambda s: s["wait_min"])
        r.w.append(f"chờ chiếm {vn(wait / (act + wait) * 100, 0)}% thời gian ({dur(wait)} trên {dur(act + wait)}); lâu nhất ở {lab(worst)}: {dur(worst['wait_min'])}")
    # chuyển kênh, chuyển giao
    ch = [s["channel"].lower() for s in steps if s["channel"]]
    sw = sum(1 for a, b in zip(ch, ch[1:]) if a != b)
    if len(ch) >= 4 and sw > len(ch) * 0.6:
        r.i.append(f"khách đổi kênh {sw} lần qua {len(ch)} bước - mỗi lần đổi là một lần dễ rơi; thông tin có đi theo khách không?")
    ac = [actor(s["frontstage"][0]) for s in steps if s["frontstage"] and actor(s["frontstage"][0])]
    ho = sum(1 for a, b in zip(ac, ac[1:]) if a != b)
    if len(set(ac)) >= 4 and ho >= 4:
        r.i.append(f"khách gặp {len(set(ac))} vai khác nhau, chuyển giao {ho} lần - khách có phải kể lại từ đầu mỗi lần không?")


def score(s):
    """Điểm ưu tiên của một điểm đau: cảm xúc thấp + chờ lâu + có điểm hỏng."""
    sc = 0.0
    if s["emotion"] is not None:
        sc += max(0, -s["emotion"]) * 2
    if s["wait_min"] >= 10:
        sc += 1
    if s["wait_min"] >= 60:
        sc += 1
    if s["fail"]:
        sc += 1
    return sc


# ---------- vẽ ----------
CW, LW, PAD, FS, LH = 184, 128, 7, 11, 14.5
MAXC = 27


def wrap(t, n=MAXC):
    out, cur = [], ""
    for w in t.split():
        while len(w) > n:
            if cur:
                out.append(cur)
                cur = ""
            out.append(w[:n - 1] + "-")
            w = w[n - 1:]
        if len(cur) + len(w) + (1 if cur else 0) <= n:
            cur = (cur + " " + w).strip()
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out or [""]


def box_h(t):
    return len(wrap(t)) * LH + 2 * PAD - 2


def cell_items(s, key):
    if key == "customer":
        return [s["customer"]] if s["customer"] else []
    if key == "touch":
        return ([s["channel"]] if s["channel"] else []) + s["evidence"]
    if key in ("pain", "opportunity", "thinking"):
        return [s[key]] if s[key] else []
    if key == "time":
        o = []
        if s["time_min"]:
            o.append("làm " + dur(s["time_min"]))
        if s["wait_min"]:
            o.append("chờ " + dur(s["wait_min"]))
        return [" · ".join(o)] if o else []
    return s[key]


def draw(sv, steps, view):
    if view == "journey":
        rows = ["customer", "touch", "thinking", "emotion", "pain", "opportunity"]
        lines = {}
        title = "Bản đồ hành trình khách hàng"
    else:
        rows = ["evidence", "customer", "frontstage", "backstage", "support", "time", "emotion", "pain", "opportunity"]
        lines = {"frontstage": "đường tương tác", "backstage": "đường tầm nhìn", "support": "đường tương tác nội bộ"}
        title = "Service blueprint"
    rows = [k for k in rows if k in ("customer", "emotion") and (k != "emotion" or any(s["emotion"] is not None for s in steps))
            or k not in ("customer", "emotion") and any(cell_items(s, k) for s in steps)]
    n = len(steps)
    W = LW + n * CW + 16
    top = 78
    o = []
    y = top
    # tiêu đề giai đoạn
    x = LW
    i = 0
    while i < n:
        j = i
        while j < n and steps[j]["_phase"] == steps[i]["_phase"]:
            j += 1
        w = (j - i) * CW
        o.append(f'<rect x="{x + 2}" y="{y}" width="{w - 4}" height="24" rx="4" fill="#2B3440"/>')
        o.append(f'<text x="{x + w / 2}" y="{y + 16}" font-size="11.5" font-weight="600" fill="#FFFFFF" text-anchor="middle">{escape(steps[i]["_phase"])}</text>')
        x += w
        i = j
    y += 32
    for k in rows:
        if k in lines:
            o.append(f'<line x1="{LW - 4}" y1="{y + 3}" x2="{W - 8}" y2="{y + 3}" stroke="#7A8088" stroke-width="1" stroke-dasharray="6 4"/>')
            o.append(f'<text x="{W - 10}" y="{y - 1}" font-size="9" fill="#7A8088" text-anchor="end" font-style="italic">{lines[k]}</text>')
            y += 12
        if k == "emotion":
            h = 96
            mid = y + h / 2
            o.append(f'<line x1="{LW}" y1="{mid}" x2="{W - 8}" y2="{mid}" stroke="#C9CDD2" stroke-dasharray="3 3"/>')
            pts = [(LW + (s["_n"] - 0.5) * CW, mid - s["emotion"] * (h / 2 - 14) / 2, s["emotion"]) for s in steps if s["emotion"] is not None]
            if len(pts) > 1:
                o.append('<polyline fill="none" stroke="#5A6470" stroke-width="2" points="' + " ".join(f"{px:.1f},{py:.1f}" for px, py, _ in pts) + '"/>')
            for px, py, e in pts:
                o.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="7" fill="{EMO_COL[int(round(e))]}" stroke="#FFFFFF" stroke-width="1.5"/>')
                o.append(f'<text x="{px:.1f}" y="{py - 11:.1f}" font-size="9.5" fill="#333" text-anchor="middle">{("+" if e > 0 else "") + vn(e)}</text>')
        else:
            h = max([sum(box_h(t) + 5 for t in cell_items(s, k)) for s in steps] + [LH + 2 * PAD]) + 3
            for s in steps:
                cx = LW + (s["_n"] - 1) * CW + 5
                cy = y
                for t in cell_items(s, k):
                    bh = box_h(t)
                    if k == "time":
                        col = "#B5651D" if s["wait_min"] >= 10 else "#444"
                        o.append(f'<text x="{cx + (CW - 10) / 2}" y="{cy + PAD + 9}" font-size="10.5" fill="{col}" text-anchor="middle">{escape(t)}</text>')
                    else:
                        st = ' stroke="#3B6EA5" stroke-width="1.3"' if k == "customer" else ' stroke="#D5D2CA" stroke-width=".8"'
                        o.append(f'<rect x="{cx}" y="{cy}" width="{CW - 10}" height="{bh}" rx="4" fill="{FILL.get(k, "#FFF")}"{st}/>')
                        for li, ln in enumerate(wrap(t)):
                            o.append(f'<text x="{cx + PAD}" y="{cy + PAD + 8 + li * LH}" font-size="{FS}" fill="#1F2328">{escape(ln)}</text>')
                    cy += bh + 5
                if k == "customer":
                    o.append(f'<circle cx="{cx + CW - 18}" cy="{y - 1}" r="8" fill="#3B6EA5"/><text x="{cx + CW - 18}" y="{y + 2.5}" font-size="9.5" fill="#FFF" text-anchor="middle" font-weight="600">{s["_n"]}</text>')
                    if s["fail"]:
                        o.append(f'<circle cx="{cx + CW - 38}" cy="{y - 1}" r="8" fill="#C0392B"/><text x="{cx + CW - 38}" y="{y + 2.5}" font-size="9.5" fill="#FFF" text-anchor="middle" font-weight="600">!</text>')
        for li, ln in enumerate(wrap(LANE_VI[k], 17)):
            o.append(f'<text x="8" y="{y + 15 + li * 13}" font-size="10.5" font-weight="600" fill="#2B3440">{escape(ln)}</text>')
        y += h + 9
    H = y + 26
    head = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" font-family="Segoe UI, Arial, sans-serif">',
            '<rect width="100%" height="100%" fill="#FFFFFF"/>',
            f'<text x="8" y="24" font-size="16" font-weight="600" fill="#111">{escape(title)}: {escape(nfc(sv.get("name", "")))}</text>']
    sub = " · ".join(x for x in [("Khách: " + nfc(sv["persona"])) if sv.get("persona") else "", ("Tình huống: " + nfc(sv["scenario"])) if sv.get("scenario") else ""] if x)
    if sub:
        head.append(f'<text x="8" y="44" font-size="11.5" fill="#444">{escape(sub[:int(W / 6.2)])}</text>')
    if sv.get("source"):
        head.append(f'<text x="8" y="61" font-size="10.5" fill="#777">Nguồn: {escape(nfc(sv["source"])[:int(W / 5.8)])}</text>')
    foot = "số trong vòng xanh: thứ tự bước"
    if any(s["fail"] for s in steps):
        foot += " · vòng đỏ (!): điểm dễ hỏng"
    if "emotion" in rows:
        foot += " · cảm xúc: -2 rất tệ … +2 rất tốt"
    o.append(f'<text x="8" y="{H - 9:.0f}" font-size="10" fill="#777">{foot}</text>')
    return "\n".join(head + o + ["</svg>"])


def opportunities(sv, steps):
    ps = sorted([s for s in steps if s["pain"] or s["fail"]], key=lambda s: (-score(s), s["_n"]))
    o = [f"# Điểm đau và cơ hội - {nfc(sv.get('name', ''))}", "",
         "Xếp theo điểm ưu tiên sơ bộ (cảm xúc thấp, chờ lâu, có điểm dễ hỏng). Đây là gợi ý thứ tự để bàn, chưa tính tần suất, số khách bị ảnh hưởng và chi phí sửa.", "",
         "| # | Bước | Giai đoạn | Cảm xúc | Chờ | Điểm đau | Điểm dễ hỏng | Cơ hội |", "|---|---|---|---|---|---|---|---|"]
    for s in ps:
        em = "" if s["emotion"] is None else vn(s["emotion"])
        cells = [str(s["_n"]), s["customer"], s["_phase"], em, dur(s["wait_min"]) if s["wait_min"] else "", s["pain"], s["fail"], s["opportunity"]]
        o.append("| " + " | ".join(c.replace("|", "/") for c in cells) + " |")
    if not ps:
        o.append("| | (chưa ghi điểm đau nào) | | | | | | |")
    return "\n".join(o) + "\n"


def summary(sv, steps):
    act = sum(s["time_min"] for s in steps)
    wait = sum(s["wait_min"] for s in steps)
    em = [s["emotion"] for s in steps if s["emotion"] is not None]
    t = f"{nfc(sv.get('name', 'Dịch vụ'))}: {len(sv.get('phases') or [])} giai đoạn, {len(steps)} bước"
    if act or wait:
        t += f"; khách làm {dur(act)}, chờ {dur(wait)}"
    if em:
        t += f"; cảm xúc trung bình {vn(sum(em) / len(em))}, thấp nhất {vn(min(em))}"
    t += f"; {sum(1 for s in steps if s['pain'])} điểm đau, {sum(1 for s in steps if s['fail'])} điểm dễ hỏng"
    return t


def main():
    ap = argparse.ArgumentParser(description="Soát và vẽ hành trình khách hàng + service blueprint")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check"); p.add_argument("spec")
    p = sub.add_parser("build"); p.add_argument("spec"); p.add_argument("--out", default="out")
    p.add_argument("--view", choices=["blueprint", "journey", "both"], default="both")
    a = ap.parse_args()
    r = Rep()
    sv = load(a.spec)
    steps = norm(sv, r)
    check(sv, steps, r)
    print(summary(sv, steps))
    if a.cmd == "build" and steps:
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        files = []
        for v in (["blueprint", "journey"] if a.view == "both" else [a.view]):
            (out / f"{v}.svg").write_text(draw(sv, steps, v), encoding="utf-8")
            files.append(f"{v}.svg")
        with open(out / "steps.csv", "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["buoc", "giai_doan", "khach_lam", "kenh", "bang_chung", "tien_sanh", "hau_truong", "ho_tro", "lam_phut", "cho_phut",
                        "cam_xuc", "diem_dau", "co_hoi", "diem_de_hong", "cach_cuu", "chi_so"])
            for s in steps:
                w.writerow([s["_n"], s["_phase"], s["customer"], s["channel"], "; ".join(s["evidence"]), "; ".join(s["frontstage"]),
                            "; ".join(s["backstage"]), "; ".join(s["support"]), vn(s["time_min"]), vn(s["wait_min"]),
                            "" if s["emotion"] is None else vn(s["emotion"]), s["pain"], s["opportunity"], s["fail"], s["recovery"], s["metric"]])
        (out / "opportunities.md").write_text(opportunities(sv, steps), encoding="utf-8")
        print(f"-> {out}: {', '.join(files)}, steps.csv, opportunities.md")
    return r.show()


if __name__ == "__main__":
    sys.exit(main())
