"""Check `danh_muc/catalog.csv` field by field (rules: docs/kiem-danh-muc.md). Never edits the catalog.

Layer 1 reads the rows only. Layer 2 compares them with blind lookups: JSON files written by models that were not shown
the value under test. A value without official evidence is `chua_xac_minh`, never `dung`.

    cd be; python -m intake.check_catalog --mang LD
    cd be; python -m intake.check_catalog --mang LD --tra ../Data/xu_ly/so_hieu/a4.json ../Data/xu_ly/so_hieu/s4.json
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlparse

from intake.legal_sources import is_official
from intake.resolve_links import is_redirect

FIELDS = ["id", "cot", "gia_tri", "nhan", "ly_do", "nguon", "opus_duoc_xu", "opus_de_xuat", "quyet_dinh"]
DOMAINS = {"LD": "lao_dong", "HN": "hon_nhan_gia_dinh", "DD": "dat_dai", "CH": "chung"}
STATUS = {"", "con_hieu_luc", "het_hieu_luc_mot_phan", "het_hieu_luc_toan_bo", "chua_co_hieu_luc", "chua_xac_dinh"}
DOWNLOAD = {"chua_tim", "da_tim_link", "da_tai", "da_duyet", "bo_qua"}
ROLES = {"Gốc", "Hợp nhất", "Sửa đổi", "Hướng dẫn", "Biểu mẫu", "Xử phạt", "Liên quan", "Hết hiệu lực (tra theo thời điểm)"}
AGENCY = (r"(?:BLĐTBXH|BNV|BTP|BTC|BYT|BXD|BCT|BCA|BNNMT|BTNMT|TANDTC|VKSNDTC|BNG|BHXH|BQP|BGDĐT|BKHĐT|BKHCN|"
          r"BGTVT|BTTTT|BNNPTNT|BVHTTDL|BDTTG|UBDT|NHNN|TTCP)")
NUMBER_FORMS = [
    r"\d{1,3}/\d{4}/U?B?T?V?QH\d{1,2}", r"\d{2,3}/\d{4}/NĐ-CP", r"\d{1,4}/(?:\d{4}/)?QĐ-(?:TTg|" + AGENCY + ")",
    r"\d{2}/\d{4}/NQ-HĐTP", rf"\d{{2,3}}/\d{{4}}/TT-{AGENCY}", rf"\d{{2,3}}/\d{{4}}/TTLT(?:-{AGENCY}){{2,}}",
    rf"\d{{1,4}}/VBHN-(?:VPQH|{AGENCY})", rf"\d{{1,3}}/\d{{4}}/VBHN-(?:LQ|NQ|PL|NĐ|TT|QĐ)-(?:VPQH|{AGENCY})",
]
NUMBER = re.compile(r"\d+/(?:\d{4}/)?(?:VBHN(?:-[A-ZĐ]+)+|(?:UBTV)?QH\d+|NĐ-CP|QĐ-(?:TTg|[A-ZĐ]+)|NQ-HĐTP|TT(?:LT)?(?:-[A-ZĐ]+)+)")
TERMS = {11: (2002, 2007), 12: (2007, 2011), 13: (2011, 2016), 14: (2016, 2021), 15: (2021, 2026), 16: (2026, 2031)}
TWO_LOOKUPS = {"P0", "P1"}  # rows of these priorities need two independent lookups before `dung`
MILESTONE = "2027-01-01"  # launch day; law that starts later in 2027 is still used, but labelled as upcoming
SAME_TITLE = 0.6  # share of the shorter title's words found in the longer one


def clean(text: str) -> str:
    return " ".join(unicodedata.normalize("NFC", text or "").split())


def slug(text: str) -> str:
    text = unicodedata.normalize("NFD", (text or "").replace("Đ", "D").replace("đ", "d"))
    return re.sub(r"[^a-z0-9]+", "-", text.encode("ascii", "ignore").decode().lower()).strip("-")


def finding(row: dict, column: str, label: str, reason: str, source: str = "", opus: bool = False) -> dict:
    out = dict.fromkeys(FIELDS, "")
    out.update(id=row["id"], cot=column, gia_tri=row.get(column, ""), nhan=label, ly_do=reason, nguon=source,
               opus_duoc_xu="co" if opus else "khong")
    return out


def _link_number(url: str) -> str | None:
    """Slug part that follows the document kind on pages whose URL carries the number; None when it carries none."""
    name = slug(urlparse(url).path.rsplit("/", 1)[-1].rsplit(".", 1)[0])
    match = re.search(r"(?:hop-nhat|luat|nghi-dinh|thong-tu|nghi-quyet|quyet-dinh|lien-tich)-so-(\d.*)", name)
    return match.group(1) if match else None


def check_rows(rows: list[dict], file_names: list[str] | None = None) -> list[dict]:
    """Layer 1: what the rows alone can prove. `file_names` = names of files in the data folder, if known."""
    out: list[dict] = []
    ids = Counter(r["id"] for r in rows)
    numbers = defaultdict(list)
    for r in rows:
        if r["official_number"]:
            numbers[clean(r["official_number"])].append(r["id"])
    files = [slug(n) for n in file_names] if file_names is not None else None
    for r in rows:
        def add(column, label, reason, opus=False):
            out.append(finding(r, column, label, reason, opus=opus))

        number, title, url = r["official_number"], r["title"], r["source_url"]
        skipped = r["download_status"] == "bo_qua"
        if ids[r["id"]] > 1:
            add("id", "lech", "trùng mã dòng")
        if DOMAINS.get(r["id"].split("-")[0]) != r["domain"]:
            add("domain", "lech", "không khớp mã dòng")
        if not number:
            add("official_number", "thieu", "trống")
        else:
            if number != clean(number) or not any(re.fullmatch(p, number) for p in NUMBER_FORMS):
                add("official_number", "lech", "không đúng mẫu số hiệu")
            term = re.search(r"/(\d{4})/(?:UBTV)?QH(\d+)$", number)
            if term and not (lambda t: t[0] <= int(term[1]) <= t[1])(TERMS.get(int(term[2]), (0, 0))):
                add("official_number", "lech", "năm không thuộc khóa Quốc hội")
            if len(numbers[clean(number)]) > 1:
                add("official_number", "lech", "trùng với " + ", ".join(i for i in numbers[clean(number)] if i != r["id"]))
            if number not in title:
                add("title", "thieu", "không ghi số hiệu của dòng")
            if "VBHN" in number and not re.search(r"\d\d/\d\d/\d{4}", title):
                add("title", "thieu", "VBHN chưa ghi ngày ký")
            if "VBHN" not in number and not skipped and re.search(r"VBHN|hợp nhất", title):
                add("title", "lech", "đòi văn bản hợp nhất nhưng số hiệu là văn bản khác")
            if re.search(r"\) và (?:NĐ|TT|NQ|VBHN)|; (?:Luật|NĐ|TT|NQ) ", title):
                add("title", "lech", "một dòng gộp nhiều văn bản")
            in_link = _link_number(url) if url else None
            if in_link is not None and not re.match(slug(number) + r"(-|$)", in_link):
                add("source_url", "lech", "số trong link khác số hiệu của dòng")
        if not r["doc_id"]:
            add("doc_id", "thieu", "trống")
        if r["role"] not in ROLES:
            add("role", "lech", "ngoài danh sách vai trò")
        if not r["groups"]:
            add("groups", "thieu", "trống")
        elif any(not re.fullmatch(r"\*|(?:LD|HN|DD)\d+", g) for g in r["groups"].split()):
            add("groups", "lech", "mã nhóm sai mẫu")
        if r["priority"] not in {"P0", "P1", "P2", "P3"}:
            add("priority", "lech", "ngoài P0-P3")
        if r["status"] not in STATUS:
            add("status", "lech", "ngoài danh sách")
        elif not r["status"]:
            add("status", "thieu", "chờ người duyệt")
        elif r["status"] == "chua_xac_dinh":
            add("status", "chua_xac_minh", "chưa xác định được hiệu lực")
        if r["role"].startswith("Hết hiệu lực") != (r["status"] == "het_hieu_luc_toan_bo") and r["status"]:
            add("role", "lech", "vai trò và tình trạng hiệu lực không khớp nhau")
        if r["download_status"] not in DOWNLOAD:
            add("download_status", "lech", "ngoài danh sách")
        elif r["download_status"] == "chua_tim" and url:
            add("download_status", "lech", "đã có link mà ghi chua_tim")
        elif r["download_status"] == "da_tim_link" and not url:
            add("download_status", "lech", "ghi da_tim_link mà không có link")
        elif r["download_status"] == "da_tai" and number and files is not None:
            if not any(slug(number) in n or n.startswith(slug(r["id"]) + "-") or n == slug(r["id"]) for n in files):
                add("download_status", "chua_xac_minh", "ghi da_tai nhưng không thấy file theo số hiệu hay mã dòng")
        if r["viec_can_lam"].startswith("Không tải - bỏ qua") != skipped:
            add("viec_can_lam", "lech", "không khớp download_status")
        if url and not is_official(url):
            add("source_url", "lech", "tên miền không chính thống")
        if url and (urlparse(url).hostname or "").removeprefix("www.") != r["source_site"].removeprefix("www."):
            add("source_site", "lech", "không khớp tên miền của link")
        if not url and not skipped:
            add("source_url", "thieu", "chưa có link chính thống")
    return out


def _official(sources: list[dict]) -> list[str]:
    """URLs that count as evidence. The link itself decides, never the model's `chinh_thong` flag or `mien` alone."""
    urls = [s.get("url_that") or s.get("url") for s in sources if s.get("chinh_thong")]
    return [u for u in urls if is_official(u)]


def _no_proof(sources: list[dict]) -> str:
    if any(is_redirect(s.get("url")) and not s.get("url_that") for s in sources):
        return "link chuyển hướng chưa giải ra địa chỉ thật (intake.resolve_links)"
    return "chỉ có nguồn ngoài hoặc link http, chưa có trang chính thống"


ABBREVIATIONS = {"BHXH": "bảo hiểm xã hội", "BHYT": "bảo hiểm y tế", "BHTN": "bảo hiểm thất nghiệp", "BLLĐ": "Bộ luật Lao động",
                 "TNLĐ": "tai nạn lao động", "BNN": "bệnh nghề nghiệp", "HĐLĐ": "hợp đồng lao động"}
KIND_WORDS = set("luat so nd tt nq nghi dinh thong tu quyet cua ve va mot dieu".split())


def _words(title: str) -> set[str]:
    title = re.sub(r"\([^)]*\)", " ", NUMBER.sub(" ", clean(title)))  # our own remarks sit in brackets
    for short, full in ABBREVIATIONS.items():
        title = re.sub(rf"\b{short}\b", full, title)
    return {w for w in slug(title).split("-") if w not in KIND_WORDS and not w.isdigit()}


def same_title(ours: str, source: str) -> bool:
    if "sua-doi" in slug(source)[:60] and "sua-doi" not in slug(ours):
        return False  # the source is an amending text, our title reads as the amended one
    small, large = sorted((_words(ours), _words(source)), key=len)
    return not small or len(small & large) / len(small) >= SAME_TITLE


def passed(row: dict, column: str, reason: str, sources: list[list[dict]]) -> dict:
    """`dung` when enough lookups bring an official source of their own. `sources` = what each lookup cites."""
    proofs = [p for p in map(_official, sources) if p]
    source, needed = proofs[0][0] if proofs else "", 2 if row["priority"] in TWO_LOOKUPS else 1
    if len(sources) < needed:
        return finding(row, column, "chua_xac_minh", "khớp nhưng mới một lượt tra", source)
    if len(proofs) < needed:
        why = f"khớp nhưng chỉ {len(proofs)}/{len(sources)} lượt có trang chính thống"
        return finding(row, column, "chua_xac_minh", why, source)
    return finding(row, column, "dung", f"{reason}{len(sources)} lượt tra", source)


def compare_number(row: dict, lookups: list[dict]) -> list[dict]:
    """Layer 2 for ordinary documents. One finding per column, `dung` included."""
    found = [x for x in lookups if x.get("tim_thay")]
    cited = [x.get("nguon") or [] for x in found]
    proof = [u for sources in cited for u in _official(sources)]
    numbers = {clean(x.get("so_hieu_nguon")) for x in found}
    dates = {x.get("ngay_ky") for x in found if x.get("ngay_ky")}
    source = proof[0] if proof else ""
    if not found:
        return [finding(row, "official_number", "chua_xac_minh", "không model nào tìm thấy")]
    if numbers != {clean(row["official_number"])}:
        return [finding(row, "official_number", "lech", "nguồn ghi " + " | ".join(sorted(numbers)), source)]
    if not proof:
        every = [s for sources in cited for s in sources]
        other = next((s.get("url_that") or s.get("url", "") for s in every), "")
        return [finding(row, "official_number", "chua_xac_minh", _no_proof(every), other)]
    out = []
    if len(found) < len(lookups):
        out.append(finding(row, "official_number", "lech", "có model tìm thấy, có model không", source))
    elif len(dates) > 1:
        out.append(finding(row, "official_number", "lech", "ngày ký khác nhau: " + " | ".join(sorted(dates)), source, True))
    else:
        out.append(passed(row, "official_number", "", cited))
    names = [x["ten"] for x in found if x.get("ten")]
    if not names:
        out.append(finding(row, "title", "chua_xac_minh", "không lấy được tên trên nguồn", source))
    elif all(same_title(row["title"], n) for n in names):
        out.append(passed(row, "title", "", cited))
    else:
        wrong = next(n for n in names if not same_title(row["title"], n))
        twins = [t for x in found for t in x.get("van_ban_trung_so") or []]
        shared = "số này có nhiều văn bản; " if any(same_title(row["title"], t.get("ten") or "-") for t in twins) else ""
        out.append(finding(row, "title", "lech", f"{shared}nguồn ghi: {wrong[:200]}", source, not shared))
    return out


def compare_vbhn(row: dict, lookups: list[dict], held: dict[str, str] | None = None) -> list[dict]:
    """Layer 2 for consolidated texts: does the catalog hold the newest one of this law? `held` = number -> row id."""
    newest = {clean(x.get("moi_nhat")) for x in lookups}
    if newest == {""}:
        return [finding(row, "official_number", "chua_xac_minh", "không tìm thấy văn bản hợp nhất nào")]
    if len(newest) > 1:
        return [finding(row, "official_number", "lech", "các lượt tra khác nhau: " + " | ".join(sorted(newest)))]
    number = newest.pop()
    cited = [[v for v in x.get("vbhn") or [] if clean(v.get("so_hieu")) == number] for x in lookups]
    hits = [v for sources in cited for v in sources]
    proof, day = _official(hits), max((v.get("ngay_ky") or "" for v in hits), default="")
    source = proof[0] if proof else ""
    if clean(row["official_number"]) != number and number in (held or {}):
        return [passed(row, "official_number", f"bản mới nhất {number} đã có ở {held[number]}, ", cited)]
    if clean(row["official_number"]) != number:
        label = "cu" if "VBHN" in row["official_number"] else "thieu"
        note = "" if proof else "; chưa có trang chính thống"
        later = sorted({a["so_hieu"] for x in lookups for a in x.get("sua_doi_gan_nhat") or []
                        if x.get("con_sua_doi_chua_gop") == "khong" and (a.get("ngay_hieu_luc") or "") > MILESTONE})
        if later:
            note += "; giữ thêm bản đang có, vì bản mới gộp cả phần sắp áp dụng: " + ", ".join(later)
        return [finding(row, "official_number", label, f"bản mới nhất {number} ({day or 'chưa rõ ngày'}){note}", source)]
    if not proof:
        return [finding(row, "official_number", "chua_xac_minh", _no_proof(hits))]
    shown = re.search(r"(\d\d)/(\d\d)/(\d{4})", row["title"])
    if day and shown and "-".join(reversed(shown.groups())) != day:
        return [finding(row, "title", "lech", f"ngày ký trên nguồn {day}", source)]
    recent = [a for x in lookups for a in x.get("sua_doi_gan_nhat") or []]
    missing = any(x.get("con_sua_doi_chua_gop") != "khong" for x in lookups)
    if missing and not (recent and all((a.get("ngay_hieu_luc") or "") > MILESTONE for a in recent)):
        return [finding(row, "official_number", "lech", "có thể còn văn bản sửa đổi chưa gộp", source)]
    return [passed(row, "official_number", "mới nhất, ", cited)]


def compare(rows: list[dict], lookups: list[dict]) -> list[dict]:
    held = {clean(r["official_number"]): r["id"] for r in rows if r["official_number"]}
    by_id = defaultdict(list)
    for x in lookups:
        by_id[x["id"]].append(x)
    out = []
    for r in rows:
        consolidated = [x for x in by_id[r["id"]] if "moi_nhat" in x]
        plain = [x for x in by_id[r["id"]] if "moi_nhat" not in x]
        if plain:
            out += compare_number(r, plain)
        if consolidated:
            out += compare_vbhn(r, consolidated, held)
        if not plain and not consolidated:
            out.append(finding(r, "official_number", "chua_xac_minh", "chưa có lượt tra nào"))
    return out


def main() -> int:
    from data_paths import catalog_dir, data_root, require_dir, work_dir

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mang", choices=sorted(DOMAINS), help="chỉ kiểm một mảng; bỏ trống = cả danh mục")
    ap.add_argument("--catalog", type=Path, help="bản danh mục khác (vd bản sao có lỗi cài sẵn)")
    ap.add_argument("--tra", type=Path, nargs="*", default=[], help="file JSON kết quả tra mù")
    ap.add_argument("--ra", type=Path, help="file kết quả; mặc định xu_ly/kiem_duyet/<mảng>.csv")
    a = ap.parse_args()
    with (a.catalog or catalog_dir() / "catalog.csv").open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    names = [p.name for p in data_root().rglob("*") if p.suffix.lower() in {".pdf", ".doc", ".docx", ".html", ".md"}]
    results = check_rows(rows, names)
    if a.tra:
        results += compare(rows, [x for f in a.tra for x in json.loads(f.read_text(encoding="utf-8-sig"))])
    if a.mang:
        results = [r for r in results if r["id"].startswith(a.mang + "-")]
    target = a.ra or require_dir(work_dir(), "xu_ly/") / "kiem_duyet" / f"{a.mang or 'tat_ca'}.csv"
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, FIELDS)
        writer.writeheader()
        writer.writerows(results)
    for (column, label, reason), n in Counter(
        (r["cot"], r["nhan"], re.split(r": | \(|trùng với", r["ly_do"])[0]) for r in results
    ).most_common():
        print(f"{n:4} {column:16} {label:14} {reason}")
    print(f"-> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
