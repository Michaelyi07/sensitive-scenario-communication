"""Acceptance tests for the sensitive-scenario communication chapter.

Each test maps to one acceptance criterion; checks run against the delivered
artifacts (scenario_block.csv, data/scenarios.json, chapter Markdown).

Run: python -m pytest tests/ -v
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import validator  # noqa: E402


def rows():
    return validator.load_csv()


def data():
    return validator.load_json()


def test_chapter_markdown_and_word_exist():
    assert (ROOT / "sensitive_scenarios_chapter.md").exists()
    assert (ROOT / "sensitive_scenarios_chapter.docx").exists()


def test_csv_block_table_columns():
    assert list(rows()[0].keys()) == ["scenario", "principles", "formula", "written", "im"]


def test_six_scenarios_verbatim_with_four_fields():
    problems = validator.check_blocks(rows())
    assert problems == []
    assert len(rows()) == 6
    assert [r["scenario"] for r in rows()] == validator.SCENARIO_NAMES_VERBATIM


def test_im_scripts_within_100_chars_nfc():
    over = validator.check_im_lengths(rows())
    assert over == {}


def test_every_scenario_has_incorrect_revised_pair():
    problems, pairs = validator.check_pairs(data())
    assert problems == []
    assert pairs >= 6


def test_cancellation_templates_no_amount_and_final_authority():
    problems = validator.check_cancellation(data())
    assert problems == []


def test_amount_pattern_rejects_money_but_keeps_dates():
    hits = validator.AMOUNT_PATTERN.findall("退还 630 元 / 8.5 折 / ¥120")
    assert len(hits) == 3
    assert validator.AMOUNT_PATTERN.findall("提前 30 天，15 个工作日，48 小时内") == []


def test_fictional_only_scan_zero_hits():
    problems = validator.check_fictional(data())
    assert problems == []


def test_pass_fail_report_generated_and_all_pass():
    import json
    report_path = ROOT / "pass_fail_report.json"
    assert report_path.exists(), "run `python validator.py` to generate pass_fail_report.json"
    rep = json.loads(report_path.read_text(encoding="utf-8"))
    assert rep["all_pass"] is True
    assert all(c["result"] == "PASS" for c in rep["checks"])
