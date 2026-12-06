"""Acceptance validation for the sensitive-scenario communication chapter.

Reads data/scenarios.json, scenario_block.csv and sensitive_scenarios_chapter.md,
produces pass_fail_report.json (one row per acceptance threshold, result=PASS|FAIL).
Exit code 1 on any FAIL.

Run: python validator.py
"""
import csv
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
JSON_SRC = ROOT / "data" / "scenarios.json"
CSV_PATH = ROOT / "scenario_block.csv"
MD_PATH = ROOT / "sensitive_scenarios_chapter.md"
DOCX_PATH = ROOT / "sensitive_scenarios_chapter.docx"
REPORT = ROOT / "pass_fail_report.json"

SCENARIO_NAMES_VERBATIM = [
    "会员投诉", "会员权益或服务内容调整", "活动延期或取消",
    "系统故障与维护", "隐私与数据询问", "负面舆情初步回应",
]
CANCELLATION_SCENARIO = "活动延期或取消"
FINAL_AUTHORITY_PHRASE = "具体金额以系统为准"
# 金额/费用数字计算模式（日期、时段、天数、工作日等非金额数字不计）
AMOUNT_PATTERN = re.compile(r"(¥\s*\d|\d+(?:\.\d+)?\s*元|\d+(?:\.\d+)?\s*块|\d+\s*折)")
PHONE_PATTERNS = [re.compile(r"1[3-9]\d{9}"), re.compile(r"\d{3,4}-\d{7,8}")]
EMAIL_PATTERN = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
URL_PATTERN = re.compile(r"https?://")
REAL_BRAND_DENYLIST = [
    "阿里巴巴", "腾讯", "百度", "字节跳动", "美团", "京东", "华为", "小米",
    "网易", "微博", "支付宝", "Apple", "Google", "Microsoft", "Facebook", "亚马逊",
]


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def load_csv():
    with open(CSV_PATH, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    return rows


def load_json():
    return json.loads(JSON_SRC.read_text(encoding="utf-8"))


def check_blocks(rows):
    """AC1: 6 scenario rows, each with principles/formula/written/im non-empty."""
    problems = []
    names = [r["scenario"] for r in rows]
    if names != SCENARIO_NAMES_VERBATIM:
        problems.append(f"scenario names drift: {names}")
    for r in rows:
        for col in ("principles", "formula", "written", "im"):
            if not r.get(col, "").strip():
                problems.append(f"{r['scenario']}.{col} empty")
    return problems


def check_im_lengths(rows):
    """AC2: every IM script <= 100 chars counted in NFC with punctuation included."""
    return {r["scenario"]: len(nfc(r["im"])) for r in rows
            if len(nfc(r["im"])) > 100}


def check_pairs(data):
    """AC3: >= 1 incorrect/revised pair per scenario, each with the fixed rule noted."""
    problems = []
    pairs = 0
    for s in data["scenarios"]:
        has_pair = bool(s.get("incorrect", "").strip()) and bool(s.get("revised", "").strip())
        if not has_pair:
            problems.append(f"{s['scenario']}: missing incorrect/revised pair")
        if not s.get("pair_rule", "").strip():
            problems.append(f"{s['scenario']}: missing fixed-rule note")
        if has_pair and s.get("pair_rule", "").strip():
            pairs += 1
    return problems, pairs


def check_cancellation(data):
    """AC4: cancellation templates (written+im, standard scripts only) carry no amount
    arithmetic and state that the system is the final authority."""
    s = next(x for x in data["scenarios"] if x["scenario"] == CANCELLATION_SCENARIO)
    targets = {"written": s["written"], "im": s["im"], "revised": s["revised"]}
    problems = []
    for name, text in targets.items():
        t = nfc(text)
        hits = AMOUNT_PATTERN.findall(t)
        if hits:
            problems.append(f"{CANCELLATION_SCENARIO}.{name} amount pattern: {hits}")
        if FINAL_AUTHORITY_PHRASE not in t:
            problems.append(f"{CANCELLATION_SCENARIO}.{name} missing final-authority phrase")
    return problems


def docx_text(path=DOCX_PATH):
    """Extract text from the delivered docx (stdlib zipfile + regex on document.xml)."""
    if not path.exists():
        return ""
    import zipfile
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
    return re.sub(r"<[^>]+>", "", xml)


def check_fictional(data):
    """AC5: no real brand words, phone numbers, emails or URLs in any deliverable text."""
    problems = []
    corpus = []
    for s in data["scenarios"]:
        corpus.append(s["written"]); corpus.append(s["im"])
        corpus.append(s["incorrect"]); corpus.append(s["revised"])
        corpus.extend(s["principles"]); corpus.extend(s["banned_phrases"])
    md = MD_PATH.read_text(encoding="utf-8") if MD_PATH.exists() else ""
    corpus.append(md)
    csv_text = CSV_PATH.read_text(encoding="utf-8-sig") if CSV_PATH.exists() else ""
    corpus.append(csv_text)
    corpus.append(docx_text())
    for text in corpus:
        t = nfc(text)
        for brand in REAL_BRAND_DENYLIST:
            if brand in t:
                problems.append(f"real brand hit: {brand}")
        for pat in PHONE_PATTERNS:
            m = pat.search(t)
            if m:
                problems.append(f"phone-like hit: {m.group(0)}")
        if EMAIL_PATTERN.search(t):
            problems.append("email-like hit")
        if URL_PATTERN.search(t):
            problems.append("url-like hit")
    return problems


def build_checks():
    checks = []

    def add(cid, expected, actual, ok):
        checks.append({"check_id": cid, "expected": expected, "actual": actual,
                       "result": "PASS" if ok else "FAIL"})

    rows = load_csv()
    data = load_json()

    add("chapter_md_exists", "sensitive_scenarios_chapter.md present", str(MD_PATH.exists()), MD_PATH.exists())
    add("chapter_docx_exists", "sensitive_scenarios_chapter.docx present", str(DOCX_PATH.exists()), DOCX_PATH.exists())
    add("csv_columns", "columns = scenario,principles,formula,written,im",
        str(list(rows[0].keys()) if rows else "no rows"),
        rows and list(rows[0].keys()) == ["scenario", "principles", "formula", "written", "im"])

    problems = check_blocks(rows)
    add("six_scenarios_four_fields", "6 verbatim scenarios, principles/formula/written/im all non-empty",
        f"{len(rows)} rows, {len(problems)} problems: {problems[:3]}", len(rows) == 6 and not problems)

    over = check_im_lengths(rows)
    lens = {r["scenario"]: len(nfc(r["im"])) for r in rows}
    add("im_within_100_chars", "every IM script <= 100 chars (NFC, punctuation included)",
        f"lengths {lens}, over-limit: {over}", not over)

    problems, pairs = check_pairs(data)
    add("incorrect_revised_pairs", ">= 1 incorrect/revised pair per scenario (6 pairs total)",
        f"{pairs} pairs, problems: {problems[:3]}", pairs >= 6 and not problems)

    problems = check_cancellation(data)
    add("cancellation_no_amount_final_authority",
        "cancellation templates: 0 amount pattern, final-authority phrase present",
        f"{len(problems)} problems: {problems[:3]}", not problems)

    problems = check_fictional(data)
    add("fictional_only_scan", "0 real-brand / phone / email / URL hits",
        f"{len(problems)} hits: {problems[:5]}", not problems)

    report = {"checks": checks}
    report["all_pass"] = all(c["result"] == "PASS" for c in checks)
    return report


def main() -> int:
    report = build_checks()
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    for c in report["checks"]:
        print(f"[{c['result']}] {c['check_id']}: expected {c['expected']}; actual {c['actual']}")
    print(f"ALL_PASS={report['all_pass']}")
    return 0 if report["all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
