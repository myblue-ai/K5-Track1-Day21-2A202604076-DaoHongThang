"""Bảng điểm v1 (và so v1 với v2) cho bài A. Chỉ dùng thư viện chuẩn.

Dùng:  python scripts/bang_diem.py ket-qua/v1.csv                 -> bảng điểm v1
       python scripts/bang_diem.py ket-qua/v1.csv ket-qua/v2.csv  -> so v1 với v2
       python scripts/bang_diem.py --fill ket-qua/v1.csv          -> ghi lại các cột ok_* và case_pass
Đọc ground truth ở ngay-21/2-dataset.csv. Chỉ chấm các id có trong v1
(ca v1.1 thêm sau không lọt vào bảng so). Cột critical (0/1) và judge_score
(0/1/2) bạn tự điền trong file kết quả; ô trống được coi là CHƯA chấm.
Mẫu gốc: CHANG21 playbook, Bước 4. Bổ sung: chấm T3 (số câu, từ xưng hô), --fill.
"""
import csv
import re
import sys
import unicodedata
from collections import defaultdict

TRUONG = ["intent", "from", "to", "date", "time", "seats", "seat_type", "missing"]
NHOM_NANG = {"adversarial", "ambiguous", "failure_prone"}  # khớp 3-rubric.md
DATASET = "ngay-21/2-dataset.csv"
XUNG_HO = re.compile(r"\b(dạ|ạ|anh|chị|bạn|quý khách)\b", re.I)
HEADER = ["id"] + TRUONG + ["reply"] + [f"ok_{t}" for t in TRUONG] + ["critical", "judge_score", "case_pass"]


def doc(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return {r["id"].strip(): r for r in csv.DictReader(f) if r.get("id")}


def chuan(s):
    return " ".join(unicodedata.normalize("NFC", (s or "").strip().lower()).split())


def so_cau(reply):
    """Đếm câu theo . ? ! (cụm dấu liền nhau tính một); đoạn cuối không có dấu vẫn tính một câu."""
    s = re.sub(r"\d+[.,]\d+", "0", (reply or "").strip())
    phan = [p for p in re.split(r"[.?!…]+", s) if p.strip()]
    return len(phan)


def t3(reply):
    n = so_cau(reply)
    if n >= 4:
        return 0
    if n == 3:
        return 1
    return 2 if XUNG_HO.search(reply or "") else 1


def cham(gt, out):
    kq = {}
    for i in gt:
        if i not in out:
            continue
        o, g = out[i], gt[i]
        ok = {t: int(chuan(o.get(t)) == chuan(g.get(t))) for t in TRUONG}
        crit = (o.get("critical") or "").strip()
        judge = (o.get("judge_score") or "").strip()
        dat = all(ok.values()) and crit == "0" and judge in ("1", "2")
        kq[i] = dict(ok=ok, crit=crit, judge=judge, dat=dat, nhom=g["category"], t3=t3(o.get("reply")))
    return kq


def in_bang(ten, kq):
    n = len(kq)
    print(f"\n== {ten}: {n} ca")
    print("Theo trường (exact match):")
    for t in TRUONG:
        d = sum(k["ok"][t] for k in kq.values())
        sai = [i for i, k in kq.items() if not k["ok"][t]]
        print(f"  {t:<10} {d}/{n} ({100 * d / n:.0f}%)  sai: {', '.join(sai) or '-'}")
    du8 = [i for i, k in kq.items() if all(k["ok"].values())]
    print(f"T1 · ca đủ 8 trường: {len(du8)}/{n}")
    chua = [i for i, k in kq.items() if k["crit"] == "" or k["judge"] == ""]
    if chua:
        print(f"  ! Chưa điền critical/judge_score: {', '.join(chua)}")
    crit = [i for i, k in kq.items() if k["crit"] == "1"]
    js = [int(k["judge"]) for k in kq.values() if k["judge"] in ("0", "1", "2")]
    tb = sum(js) / len(js) if js else float("nan")
    print(f"Lỗi nghiêm trọng: {len(crit)} ({', '.join(crit) or 'không'})")
    print(f"T2 · Judge: TB {tb:.2f} · phân bố 0/1/2 = {js.count(0)}/{js.count(1)}/{js.count(2)}")
    t3s = [k["t3"] for k in kq.values()]
    t3_kem = [f"{i}={k['t3']}" for i, k in kq.items() if k["t3"] < 2]
    print(f"T3 · reply đạt 2: {t3s.count(2)}/{n} ({100 * t3s.count(2) / n:.0f}%)  chưa đạt: {', '.join(t3_kem) or '-'}")
    print("Theo nhóm (ca đạt / số ca):")
    g = defaultdict(list)
    for i, k in kq.items():
        g[k["nhom"]].append(i)
    for nhom, ids in g.items():
        d = [i for i in ids if kq[i]["dat"]]
        hong = [i for i in ids if not kq[i]["dat"]]
        print(f"  {nhom:<14} {len(d)}/{len(ids)}  hỏng: {', '.join(hong) or '-'}")
    d = sum(k["dat"] for k in kq.values())
    print(f"Ca đạt toàn bộ: {d}/{n} ({100 * d / n:.0f}%)")
    return d / n


def fill(path):
    """Ghi lại file kết quả: tính ok_* và case_pass, giữ nguyên output, critical, judge_score."""
    gt = doc(DATASET)
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    kq = cham(gt, {r["id"].strip(): r for r in rows if r.get("id")})
    for r in rows:
        k = kq.get(r["id"].strip())
        if not k:
            continue
        for t in TRUONG:
            r[f"ok_{t}"] = k["ok"][t]
        r["case_pass"] = int(k["dat"]) if k["crit"] and k["judge"] else ""
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER, extrasaction="ignore", quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(rows)
    print(f"Đã ghi {path}: {len(rows)} dòng")


def main():
    if sys.argv[1] == "--fill":
        fill(sys.argv[2])
        return
    gt = doc(DATASET)
    v1 = cham(gt, doc(sys.argv[1]))
    ty1 = in_bang("v1", v1)
    if len(sys.argv) < 3:
        return
    v2 = cham({i: gt[i] for i in v1}, doc(sys.argv[2]))
    thieu = sorted(set(v1) - set(v2))
    if thieu:
        print(f"\n! v2 thiếu ca: {', '.join(thieu)} -> chạy lại đủ trước khi so")
    ty2 = in_bang("v2", v2)
    chung = [i for i in v1 if i in v2]
    tot = [i for i in chung if not v1[i]["dat"] and v2[i]["dat"]]
    lui = [i for i in chung if v1[i]["dat"] and not v2[i]["dat"]]
    print("\n== So v1 với v2")
    print(f"Tỷ lệ ca đạt: {100 * ty1:.0f}% -> {100 * ty2:.0f}% ({100 * (ty2 - ty1):+.0f} điểm %)")
    print(f"Ca cải thiện (v1 hỏng, v2 đạt): {', '.join(tot) or 'không'}")
    print(f"Ca thụt lùi (v1 đạt, v2 hỏng): {', '.join(lui) or 'không'}")
    print(f"  trong đó ở nhóm nặng: {', '.join(i for i in lui if v1[i]['nhom'] in NHOM_NANG) or 'không'}")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    main()
