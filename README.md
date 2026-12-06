# Sensitive-Scenario Communication Chapter (Tone Guide)

The sensitive-scenario chapter of the tone guide for a business membership space:
6 scenarios — 会员投诉, 会员权益或服务内容调整, 活动延期或取消, 系统故障与维护,
隐私与数据询问, 负面舆情初步回应 — each with principles, a structural formula
(先承认，再担责，再行动，最后跟进), a written version (站内信 or 邮件), an
instant-messaging version (≤ 100 characters, NFC count, punctuation included),
one incorrect-example-and-revised pair with the rule it fixes, and a list of
banned phrasings.

All examples are fictional (fictional companies 北辰咨询 / 流明文化 / 星桥贸易,
fictional events and clause names). No real enterprise, name or contact
information appears anywhere; no client name appears in this repository.

## Contents

| File | Purpose |
|---|---|
| `sensitive_scenarios_chapter.md` | the chapter (Markdown deliverable) |
| `sensitive_scenarios_chapter.docx` | the chapter (Word deliverable) |
| `scenario_block.csv` | machine-readable block table: scenario, principles, formula, written, im |
| `data/scenarios.json` | single content source (all scenario fields) |
| `build_chapter.py` | regenerates the Markdown chapter and the CSV from the JSON source |
| `validator.py` | acceptance validation; regenerates `pass_fail_report.json` (exit 1 on any FAIL) |
| `pass_fail_report.json` | one row per acceptance threshold (check_id / expected / actual / result) |
| `tests/test_deliverables.py` | 9 acceptance tests mapped to the acceptance criteria |
| `pytest.ini` | test config (`pythonpath = .`) |
| `README.md` | this file |

## Environment used for verification

- OS: Windows Server 2025 x64 (win32)
- Python 3.13.14 in an isolated project venv (stdlib only + pytest 9.2.0)
- Word deliverable built with the in-house python-docx pipeline (python-docx
  venv), then passed through two structural gates:
  `docx_precheck.py` (layout: keepNext / numPr / pBdr / fonts — all clear) and
  `docx_output_qa.py` (output-side content QA — PASS: no markdown residue, no
  declarative/version blocks, no absolute wording, no emoji, no decorative
  symbols, no mixed-code characters).

## Run

```bash
python build_chapter.py     # regenerate chapter Markdown + CSV from data/scenarios.json
python validator.py         # regenerate pass_fail_report.json
```

## Test

```bash
python -m pytest tests/ -v
```

9 tests, all passing on the delivered commit; see the raw output in the
delivery note.

## Acceptance-criteria mapping

1. **All 6 scenarios include principles, structural formulas, written versions,
   and instant messaging versions** → `scenario_block.csv` has 6 rows with
   principles/formula/written/im all non-empty; scenario names verbatim from the
   order text. Checks `six_scenarios_four_fields`, `csv_columns`;
   tests `test_six_scenarios_verbatim_with_four_fields`, `test_csv_block_table_columns`.
2. **All instant messaging scripts are no more than 100 characters** → NFC
   normalized length (punctuation included) recorded per scenario in
   `pass_fail_report.json` (measured 57–77); check `im_within_100_chars`;
   test `test_im_scripts_within_100_chars_nfc`.
3. **Each scenario has at least 1 incorrect example and a revised version** →
   6 pairs, each with the rule it fixes; check `incorrect_revised_pairs`;
   test `test_every_scenario_has_incorrect_revised_pair`.
4. **The event cancellation scripts do not include specific amount calculations,
   and state that the system is the final authority** → the 活动延期或取消
   standard scripts (written + im + revised) carry zero amount-pattern hits
   (regex `¥\d / \d+元 / \d+块 / \d+折` — dates, hours and day counts do not
   match) and contain 「具体金额以系统为准」; the incorrect example deliberately
   shows a violating script and is excluded from this check by design. Check
   `cancellation_no_amount_final_authority`;
   tests `test_cancellation_templates_no_amount_and_final_authority`,
   `test_amount_pattern_rejects_money_but_keeps_dates`.
5. **All examples are fictional events and companies, with no real names or
   contact information** → denylist scan (16 real-brand words, CN mobile and
   landline patterns, email and URL patterns) over every scenario field plus the
   chapter Markdown returns zero hits; check `fictional_only_scan`;
   test `test_fictional_only_scan_zero_hits`.

## Regeneration note

`sensitive_scenarios_chapter.md` and `scenario_block.csv` are generated from
`data/scenarios.json` by `build_chapter.py`. `validator.py` regenerates
`pass_fail_report.json` deterministically from the delivered artifacts. The
Word file is rendered from the Markdown by the in-house docx pipeline and
passes the two structural gates listed above.
