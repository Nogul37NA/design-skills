"""uxcopy.py - soát và đóng gói chữ giao diện (microcopy) tiếng Việt.
Chỉ thư viện chuẩn Python.

  py uxcopy.py lint strings.json           # soát từng chuỗi theo loại (nút, tiêu đề, lỗi, rỗng, xác nhận…) và cả bộ
                                           # (xưng hô, thuật ngữ, kiểu bỏ dấu, ký hiệu tiền, chữ chưa dịch, trùng khoá)
  py uxcopy.py deck strings.json --out out # bảng chữ: copy-deck.html (theo màn hình), strings.csv, vi.json (khoá -> chữ)
  py uxcopy.py diff old.json new.json      # so hai phiên bản: thêm, xoá, đổi chữ (để báo lập trình và người dịch)

strings.json:
  {"product": "", "pronoun": "bạn", "lang": "vi",
   "glossary": [{"use": "đăng nhập", "avoid": ["login", "sign in"]}],
   "strings": [{"key": "cart.empty.title", "type": "title", "text": "", "max": 40, "note": ""}]}
  type: button, link, title, label, placeholder, hint, error, empty, success, toast, confirm, tooltip, notification, body
Mã thoát: 1 nếu có LỖI.
"""
import argparse
import csv
import html
import json
import pathlib
import re
import sys
import unicodedata

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

esc = html.escape

LIMIT = {"button": 24, "link": 32, "title": 50, "label": 30, "placeholder": 40, "hint": 100, "error": 120, "empty": 140,
         "success": 100, "toast": 80, "confirm": 140, "tooltip": 80, "notification": 110, "body": 0}
TYPE_VI = {"button": "nút", "link": "liên kết", "title": "tiêu đề", "label": "nhãn", "placeholder": "chữ gợi ý trong ô", "hint": "gợi ý",
           "error": "lỗi", "empty": "trạng thái rỗng", "success": "thành công", "toast": "thông báo nổi", "confirm": "xác nhận",
           "tooltip": "chú giải", "notification": "thông báo đẩy", "body": "đoạn văn"}
VAGUE_BAD = {"ok", "okay", "yes", "no", "có", "không", "submit", "click here", "bấm vào đây", "nhấn vào đây", "tại đây", "ở đây", "click"}
VAGUE_SOFT = {"gửi", "xác nhận", "tiếp tục", "xem thêm", "đồng ý", "hoàn tất", "xong", "tìm hiểu thêm", "chi tiết"}
BLAME = [r"bạn (đã )?nhập sai", r"bạn (đã )?(làm|điền|chọn) sai", r"không hợp lệ", r"sai định dạng", r"\binvalid\b", r"\billegal\b",
         r"bị cấm", r"lỗi của bạn", r"bạn quên"]
JARGON = [r"\bnull\b", r"\bundefined\b", r"\bexception\b", r"\berror code\b", r"(?:lỗi|error|mã|code|\()\s*[45]\d\d\b",r"\btimeout\b", r"\bserver\b", r"\brequest\b",
          r"\btoken\b", r"\bAPI\b", r"\bdatabase\b", r"\bsession\b", r"\bfailed\b", r"\bNaN\b", r"hệ thống gặp sự cố kỹ thuật",
          r"lỗi không xác định", r"\bparameter\b"]
NEXT_STEP = r"thử lại|kiểm tra|nhập|chọn|liên hệ|hãy|cần|ví dụ|tải lại|đợi|quay lại|đăng nhập|cập nhật|bật|gọi|đổi|dùng|thêm|bỏ|xoá|xóa|giảm|tăng"
ENGLISH = ["submit", "cancel", "login", "log in", "sign in", "sign up", "logout", "log out", "save", "delete", "edit", "loading", "error",
           "success", "back", "next", "search", "settings", "password", "username", "upload", "download", "done", "close", "skip",
           "continue", "confirm", "retry", "apply", "checkout", "add to cart", "learn more", "read more", "view all", "welcome"]
PRONOUNS = [("bạn", r"\bbạn\b"), ("quý khách", r"\bquý khách\b"), ("anh/chị", r"\banh\s*/?\s*chị\b"), ("mình (gọi người dùng)", r"\bcủa mình\b"),
            ("quý vị", r"\bquý vị\b")]
WE = [("chúng tôi", r"\bchúng tôi\b"), ("chúng mình", r"\bchúng mình\b"), ("tụi mình", r"\btụi mình\b"), ("bên mình", r"\bbên mình\b"),
      ("shop", r"\bshop\b")]
CURRENCY = [("đ", r"\d\s?đ\b"), ("₫", r"\d\s?₫"), ("VND", r"\d\s?VND\b"), ("VNĐ", r"\d\s?VNĐ\b"), ("đồng", r"\d\s?đồng\b")]
TONE_OLD = re.compile(r"\b(?!qu)\w*(?:o[àáảãạ]|o[èéẻẽẹ]|u[ỳýỷỹỵ])\b", re.I)
TONE_NEW = re.compile(r"\b(?!qu)\w*(?:[òóỏõọ][ae]|[ùúủũụ]y)\b", re.I)
PLACEHOLDER = re.compile(r"lorem ipsum|\bTODO\b|\bTBD\b|x{4,}|^\s*\.\.\.\s*$", re.I)
VAR = re.compile(r"\{[^{}]*\}")


class Rep:
    def __init__(self):
        self.e, self.w, self.i = [], [], []

    def done(self, ok="Không phát hiện lỗi."):
        seen = set()
        for tag, arr in (("THÔNG TIN", self.i), ("CẢNH BÁO", self.w), ("LỖI", self.e)):
            for m in arr:
                if (tag, m) not in seen:
                    seen.add((tag, m))
                    print(f"{tag} {m}")
        if not self.e and not self.w and ok:
            print(ok)
        return 1 if self.e else 0


def load(path, r):
    try:
        d = json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as ex:
        r.e.append(f"Không đọc được {path}: {ex}")
        return None
    if isinstance(d, dict) and "strings" not in d and all(isinstance(v, str) for v in d.values()):
        d = {"strings": [{"key": k, "text": v} for k, v in d.items()]}       # tệp khoá -> chữ phẳng
    if not isinstance(d, dict) or not isinstance(d.get("strings"), list):
        r.e.append("Cần {\"strings\": [...]} hoặc tệp phẳng khoá -> chữ")
        return None
    return d


def guess_type(key):
    k = key.lower()
    for t, pat in (("error", r"err"), ("placeholder", r"placeholder"), ("hint", r"hint|help"), ("button", r"btn|button|cta|submit|action"),
                   ("empty", r"empty"), ("success", r"success"), ("toast", r"toast|snack"), ("confirm", r"confirm"), ("tooltip", r"tooltip"),
                   ("title", r"title|heading"), ("label", r"label"), ("link", r"link"), ("notification", r"push|notif")):
        if re.search(pat, k):
            return t
    return "body"


def plain(text):
    return VAR.sub("", text).strip()


def cmd_lint(a):
    r = Rep()
    d = load(a.spec, r)
    if d is None:
        return r.done()
    S = d["strings"]
    vi = d.get("lang", "vi") == "vi"
    gloss = d.get("glossary", [])
    allowed = {g.get("use", "").lower() for g in gloss} | {w.lower() for w in d.get("allow", [])}
    keys, texts_by_norm = {}, {}
    used_pron, used_we, used_cur, old_tone, new_tone = {}, {}, {}, [], []
    n_please = n_guess = 0
    for idx, s in enumerate(S):
        key = str(s.get("key") or f"(dòng {idx + 1})")
        text = s.get("text")
        if not s.get("key"):
            r.e.append(f"Chuỗi thứ {idx + 1}: thiếu key")
        if key in keys:
            r.e.append(f"{key}: trùng khoá")
        keys[key] = 1
        if not isinstance(text, str) or not text.strip():
            r.e.append(f"{key}: chữ rỗng")
            continue
        typ = s.get("type")
        if typ not in LIMIT:
            if typ:
                r.w.append(f"{key}: type '{typ}' không thuộc {', '.join(LIMIT)}")
            typ = guess_type(key)
            n_guess += 1
        tv = TYPE_VI[typ]
        low = text.lower()
        core = plain(text)
        if PLACEHOLDER.search(text):
            r.e.append(f"{key}: còn chữ giữ chỗ \"{text[:40]}\"")
            continue
        if unicodedata.normalize("NFC", text) != text:
            r.w.append(f"{key}: chữ chưa chuẩn hoá NFC (dấu tổ hợp rời) - dễ lỗi tìm kiếm và hiển thị")
        if text != text.strip():
            r.w.append(f"{key}: thừa khoảng trắng đầu/ cuối")
        if "  " in text:
            r.w.append(f"{key}: hai khoảng trắng liền nhau")
        if "..." in text:
            r.i.append(f"{key}: dùng dấu ba chấm một ký tự (…) thay cho ba dấu chấm")
        if re.search(r"\s[,.;:!?]", text):
            r.w.append(f"{key}: khoảng trắng trước dấu câu")
        if text.count("{") != text.count("}"):
            r.e.append(f"{key}: ngoặc biến không cân ({{ }})")
        if re.search(r"%[sd@]|%\d\$", text):
            r.i.append(f"{key}: biến không tên (%s, %d) - đặt tên ({{count}}) để người dịch đổi thứ tự được")
        # độ dài
        mx = s.get("max")
        n = len(text)
        if isinstance(mx, (int, float)) and mx > 0:
            if n > mx:
                r.e.append(f"{key}: {n} ký tự > giới hạn {int(mx)} - \"{text[:40]}{'…' if n > 40 else ''}\"")
        elif LIMIT[typ] and n > LIMIT[typ]:
            r.w.append(f"{key}: {tv} dài {n} ký tự (nên <= {LIMIT[typ]})")
        # viết hoa, chấm than
        letters = [c for c in core if c.isalpha()]
        if len(letters) > 4 and all(c.isupper() for c in letters):
            r.w.append(f"{key}: VIẾT HOA TOÀN BỘ - khó đọc, dấu tiếng Việt dễ dính; nếu cần kiểu chữ hoa thì để CSS lo")
        words = core.split()
        if vi and typ in ("title", "button", "label", "link") and len(words) >= 3 and all(w[:1].isupper() for w in words if w[:1].isalpha()) and not all(c.isupper() for c in letters):
            r.w.append(f"{key}: Viết Hoa Từng Chữ - tiếng Việt chỉ viết hoa chữ đầu câu và tên riêng")
        if "!!" in text or text.count("!") > 1:
            r.w.append(f"{key}: nhiều dấu chấm than")
        elif "!" in text and typ in ("error", "confirm", "label", "hint", "placeholder"):
            r.w.append(f"{key}: dấu chấm than trong {tv} - nghe như quát")
        # theo loại
        if typ in ("button", "link"):
            if core.rstrip().endswith((".", ":", "!")):
                r.w.append(f"{key}: {tv} không kết thúc bằng dấu câu")
            if low.strip(" .!") in VAGUE_BAD:
                r.w.append(f"{key}: nhãn \"{text}\" mơ hồ - viết hành động cụ thể (\"Xoá ảnh\", \"Giữ lại\")")
            elif re.search(r"bấm vào đây|nhấn vào đây|click here|tại đây", low):
                r.w.append(f"{key}: \"…vào đây\" không nói đích đến - đặt chính hành động làm nhãn; trình đọc màn hình đọc riêng nhãn này")
            elif low.strip(" .!") in VAGUE_SOFT:
                r.i.append(f"{key}: nhãn \"{text}\" chung chung - nếu được, nêu rõ làm gì với cái gì (\"Gửi yêu cầu\", \"Xem thêm 12 đánh giá\")")
            if len(words) > 5:
                r.i.append(f"{key}: {tv} {len(words)} tiếng - gọn còn 2-4 tiếng")
        if typ in ("title", "label") and core.endswith("."):
            r.w.append(f"{key}: {tv} không cần dấu chấm cuối")
        if typ == "label" and core.endswith(":"):
            r.i.append(f"{key}: nhãn không cần dấu hai chấm")
        if typ == "placeholder":
            if vi and re.match(r"(vui lòng )?(nhập|điền|chọn)\b", low):
                r.i.append(f"{key}: chữ gợi ý trong ô nên là ví dụ (\"ten@example.com\"), không lặp lại nhãn - và không thay được nhãn")
        if typ == "error":
            if not re.search(NEXT_STEP, low):
                r.w.append(f"{key}: lỗi chưa nói người dùng làm gì tiếp - \"{text[:50]}\"")
            for pat in BLAME:
                if re.search(pat, low):
                    r.w.append(f"{key}: giọng quy lỗi/ máy móc (\"{re.search(pat, low).group(0)}\") - nói điều cần có thay vì điều sai")
                    break
            if re.fullmatch(r"(đã )?(có )?(xảy ra )?lỗi( xảy ra)?\.?|error\.?|lỗi\.?", low.strip()):
                r.e.append(f"{key}: thông báo lỗi không có thông tin - nói chuyện gì xảy ra và cách xử lý")
        if typ in ("error", "toast", "empty", "confirm", "success", "notification", "hint"):
            for pat in JARGON:
                m = re.search(pat, text, re.I)
                if m:
                    r.w.append(f"{key}: thuật ngữ kỹ thuật \"{m.group(0)}\" - người dùng không cần biết; nói bằng lời thường")
                    break
        if typ == "confirm":
            if re.search(r"bạn (có )?chắc( chắn)?( không| chưa)?\s*\??$", low.strip()) and len(words) <= 6:
                r.w.append(f"{key}: \"{text}\" không nói chuyện gì sẽ xảy ra - nêu hành động và hậu quả (\"Xoá 3 ảnh? Không khôi phục được.\")")
        if typ == "empty" and len(words) <= 4:
            r.i.append(f"{key}: trạng thái rỗng quá ngắn - thêm vì sao rỗng và bước tiếp theo")
        if typ == "success" and re.fullmatch(r"(thành công|thao tác thành công|success)[.!]?", low.strip()):
            r.w.append(f"{key}: \"{text}\" không nói việc gì đã xong - \"Đã lưu địa chỉ\"")
        # cả bộ
        if vi:
            for w in ENGLISH:
                if re.search(rf"(?<![\w-]){re.escape(w)}(?![\w-])", low) and w not in allowed and not re.search(r"https?://|@", low):
                    r.w.append(f"{key}: chữ tiếng Anh chưa dịch \"{w}\" trong \"{text[:40]}\"")
                    break
            if re.search(r"\bvui lòng\b", low):
                n_please += 1
            for name, pat in PRONOUNS:
                if re.search(pat, low):
                    used_pron.setdefault(name, []).append(key)
            for name, pat in WE:
                if re.search(pat, low):
                    used_we.setdefault(name, []).append(key)
            for name, pat in CURRENCY:
                if re.search(pat, text):
                    used_cur.setdefault(name, []).append(key)
            old_tone += [(key, m.group(0)) for m in TONE_OLD.finditer(text)]
            new_tone += [(key, m.group(0)) for m in TONE_NEW.finditer(text)]
            if re.search(r"\d{1,3}(,\d{3})+(?!\d)", text):
                r.w.append(f"{key}: số kiểu Anh (1,250,000) - tiếng Việt dùng dấu chấm ngăn nghìn: 1.250.000")
            if re.search(r"\d\s?(AM|PM)\b", text, re.I):
                r.i.append(f"{key}: giờ AM/PM - tiếng Việt quen 24 giờ (14:30) hoặc \"2 giờ chiều\"")
        for g in gloss:
            for av in g.get("avoid", []):
                if re.search(rf"(?<!\w){re.escape(av.lower())}(?!\w)", low):
                    r.w.append(f"{key}: dùng \"{av}\" - bảng thuật ngữ chọn \"{g.get('use')}\"")
        norm = re.sub(r"[\W_]+", " ", low).strip()
        texts_by_norm.setdefault((typ, norm), {}).setdefault(text, []).append(key)
    for (typ, norm), variants in texts_by_norm.items():
        if len(variants) > 1:
            r.w.append(f"Cùng một câu viết {len(variants)} kiểu: " + " / ".join(f"\"{t}\" ({ks[0]})" for t, ks in variants.items()))
    want = d.get("pronoun")
    if want:
        for name, ks in used_pron.items():
            if name.split(" ")[0] != str(want).split(" ")[0] and name != want:
                r.w.append(f"Xưng hô \"{name}\" ở {len(ks)} chuỗi ({', '.join(ks[:3])}) - đã chọn gọi người dùng là \"{want}\"")
    elif len(used_pron) > 1:
        r.w.append("Gọi người dùng không nhất quán: " + "; ".join(f"\"{n}\" x{len(k)} ({k[0]})" for n, k in used_pron.items()))
    if len(used_we) > 1:
        r.w.append("Tự xưng không nhất quán: " + "; ".join(f"\"{n}\" x{len(k)} ({k[0]})" for n, k in used_we.items()))
    if len(used_cur) > 1:
        r.w.append("Ký hiệu tiền không nhất quán: " + "; ".join(f"{n} x{len(k)} ({k[0]})" for n, k in used_cur.items()))
    if old_tone and new_tone:
        r.w.append(f"Lẫn hai kiểu bỏ dấu: \"{old_tone[0][1]}\" ({old_tone[0][0]}, kiểu oà/ uỷ, {len(old_tone)} chỗ) và "
                   f"\"{new_tone[0][1]}\" ({new_tone[0][0]}, kiểu òa/ ủy, {len(new_tone)} chỗ) - chọn một kiểu cho cả sản phẩm")
    if len(S) >= 10 and n_please / len(S) > 0.3:
        r.i.append(f"\"Vui lòng\" xuất hiện ở {n_please}/{len(S)} chuỗi - lịch sự quá mức thành dài dòng; giữ cho lúc thật sự nhờ người dùng")
    if n_guess:
        r.i.append(f"{n_guess} chuỗi không khai type - đã đoán theo tên khoá; khai rõ để soát đúng luật")
    if not gloss:
        r.i.append("Chưa có glossary (thuật ngữ chọn dùng/ tránh) - khó giữ nhất quán khi nhiều người viết")
    print(f"{len(S)} chuỗi, {len(keys)} khoá; xưng hô: {', '.join(used_pron) or '-'}")
    return r.done("Không phát hiện lỗi. Máy không đánh giá được giọng và ngữ cảnh - đọc to trong màn hình thật.")


def cmd_deck(a):
    r = Rep()
    d = load(a.spec, r)
    if d is None:
        return r.done()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    S = [s for s in d["strings"] if s.get("key") and isinstance(s.get("text"), str)]
    groups = {}
    for s in S:
        groups.setdefault(str(s["key"]).split(".")[0], []).append(s)
    with open(out / "strings.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["key", "type", "text", "chars", "max", "note"])
        for s in S:
            w.writerow([s["key"], s.get("type") or guess_type(s["key"]), s["text"], len(s["text"]), s.get("max", ""), s.get("note", "")])
    (out / "vi.json").write_text(json.dumps({s["key"]: s["text"] for s in S}, ensure_ascii=False, indent=2), encoding="utf-8")
    sec = ""
    for g, items in groups.items():
        rows = ""
        for s in items:
            typ = s.get("type") or guess_type(s["key"])
            mx = s.get("max") or LIMIT.get(typ) or ""
            n = len(s["text"])
            over = " class='over'" if mx and n > mx else ""
            rows += (f"<tr><td><code>{esc(str(s['key']))}</code></td><td>{esc(TYPE_VI.get(typ, typ))}</td><td class='t'>{esc(s['text'])}</td>"
                     f"<td{over}>{n}{'/' + str(int(mx)) if mx else ''}</td><td class='m'>{esc(str(s.get('note', '')))}</td></tr>")
        sec += f"<h2>{esc(g)}</h2><table><tr><th>Khoá</th><th>Loại</th><th>Chữ</th><th>Ký tự</th><th>Ghi chú</th></tr>{rows}</table>"
    gl = "".join(f"<tr><td class='t'>{esc(str(g.get('use', '')))}</td><td>{esc(', '.join(g.get('avoid', [])))}</td><td class='m'>{esc(str(g.get('note', '')))}</td></tr>"
                 for g in d.get("glossary", []))
    page = f"""<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Bảng chữ - {esc(str(d.get('product', '')))}</title><style>
body{{margin:0 auto;max-width:1040px;padding:40px 32px;font:15px/1.5 'Segoe UI',Arial,sans-serif;color:#1F2328}}
h1{{font-size:26px;margin:0 0 4px}}h2{{font-size:17px;margin:32px 0 8px}}.m{{color:#5B6470;font-size:13px}}
table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:7px 10px;border-bottom:1px solid #E3E6EA;vertical-align:top}}
th{{font-size:11px;text-transform:uppercase;letter-spacing:.05em;color:#5B6470}}code{{font:12px Consolas,monospace}}
.t{{font-weight:500}}.over{{color:#B4321E;font-weight:600}}@media print{{body{{padding:0}}}}
</style></head><body><h1>Bảng chữ giao diện - {esc(str(d.get('product', '')))}</h1>
<p class="m">{len(S)} chuỗi · gọi người dùng là "{esc(str(d.get('pronoun', '-')))}" · số đỏ = vượt giới hạn ký tự</p>
{('<h2>Thuật ngữ</h2><table><tr><th>Dùng</th><th>Tránh</th><th>Ghi chú</th></tr>' + gl + '</table>') if gl else ''}{sec}</body></html>"""
    (out / "copy-deck.html").write_text(page, encoding="utf-8")
    print(f"{len(S)} chuỗi trong {len(groups)} nhóm -> {out}: copy-deck.html, strings.csv, vi.json")
    return r.done("")


def cmd_diff(a):
    r = Rep()
    old, new = load(a.old, r), load(a.new, r)
    if old is None or new is None:
        return r.done()
    o = {s.get("key"): s.get("text") for s in old["strings"] if s.get("key")}
    n = {s.get("key"): s.get("text") for s in new["strings"] if s.get("key")}
    add = [k for k in n if k not in o]
    rem = [k for k in o if k not in n]
    chg = [k for k in n if k in o and n[k] != o[k]]
    print(f"Thêm {len(add)}, xoá {len(rem)}, đổi chữ {len(chg)}, giữ nguyên {len(n) - len(add) - len(chg)}")
    for k in add:
        print(f"+ {k}: \"{n[k]}\"")
    for k in rem:
        print(f"- {k}: \"{o[k]}\"")
    for k in chg:
        var_o, var_n = sorted(VAR.findall(o[k] or "")), sorted(VAR.findall(n[k] or ""))
        print(f"~ {k}: \"{o[k]}\" -> \"{n[k]}\"")
        if var_o != var_n:
            r.w.append(f"{k}: biến thay đổi {var_o or '(không)'} -> {var_n or '(không)'} - lập trình viên cần sửa mã")
    if rem:
        r.i.append(f"{len(rem)} khoá bị xoá - kiểm mã còn gọi không trước khi bỏ")
    return r.done("")


def main():
    ap = argparse.ArgumentParser(description="Soát và đóng gói chữ giao diện")
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("lint")
    p.add_argument("spec")
    p.set_defaults(fn=cmd_lint)
    p = sp.add_parser("deck")
    p.add_argument("spec")
    p.add_argument("--out", default="out")
    p.set_defaults(fn=cmd_deck)
    p = sp.add_parser("diff")
    p.add_argument("old")
    p.add_argument("new")
    p.set_defaults(fn=cmd_diff)
    a = ap.parse_args()
    sys.exit(a.fn(a))


if __name__ == "__main__":
    main()
