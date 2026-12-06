"""Build the sensitive-scenario chapter (Markdown + CSV block table) from data/scenarios.json.

Run: python build_chapter.py
Outputs:
  - sensitive_scenarios_chapter.md   the deliverable chapter (Markdown)
  - scenario_block.csv               machine-readable block table (scenario,principles,formula,written,im)
"""
import csv
import json
import unicodedata
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "scenarios.json"
MD = ROOT / "sensitive_scenarios_chapter.md"
CSV = ROOT / "scenario_block.csv"


def build_md(data: dict) -> str:
    lines = []
    lines.append("# 会员空间平台语气指南 · 敏感场景沟通章节")
    lines.append("")
    lines.append("本章为语气指南中处理敏感场景的章节，覆盖 6 个场景：会员投诉、会员权益或服务内容调整、活动延期或取消、系统故障与维护、隐私与数据询问、负面舆情初步回应。每个场景给出原则、结构公式、标准话术与禁用说法，并提供书面版（站内信或邮件）与即时沟通版（群聊或客服回复，不超过 100 字）两个版本，各附 1 条错误示范与改写。所有示例均为虚构事件与虚构企业，不包含任何真实企业、真实姓名或联系方式。")
    lines.append("")
    lines.append("结构公式统一遵循「先承认，再担责，再行动，最后跟进」的四步骨架：第一步承认事实或致歉，第二步明确责任与时限，第三步给出具体行动，第四步约定反馈确认。")
    lines.append("")
    lines.append("## 一、使用总则")
    lines.append("")
    lines.append("1. 敏感场景沟通以本章标准话术为起点，按实际事项替换【占位符】后使用，替换内容不得引入本章禁用说法。")
    lines.append("2. 书面版用于站内信或邮件，即时沟通版用于群聊或客服回复；两个版本口径必须一致。")
    lines.append("3. 即时沟通版不超过 100 字（按 Unicode NFC 归一化后计数，标点计入）。")
    lines.append("4. 本章所有模板中的企业、事件、岗位与政策条款均为虚构示例，引用《会员隐私政策》条款名称仅作格式示例。")
    lines.append("")
    cn_num = ["二", "三", "四", "五", "六", "七"]
    for idx, s in enumerate(data["scenarios"]):
        lines.append(f"## {cn_num[idx]}、场景：{s['scenario']}")
        lines.append("")
        lines.append(f"订单要求锚点：{s['order_requirements']}。")
        lines.append("")
        lines.append("### 原则")
        lines.append("")
        for p in s["principles"]:
            lines.append(f"- {p}")
        lines.append("")
        lines.append("### 结构公式")
        lines.append("")
        lines.append(f"{s['formula']}。")
        lines.append("")
        for step in s["formula_steps"]:
            lines.append(f"- {step}")
        lines.append("")
        lines.append(f"### 标准话术 · 书面版（{s['written_channel']}）")
        lines.append("")
        for w in s["written"].split("\n"):
            lines.append(w)
        lines.append("")
        lines.append("### 标准话术 · 即时沟通版（群聊或客服回复，不超过 100 字）")
        lines.append("")
        lines.append(f"{s['im']}")
        lines.append("")
        lines.append("### 错误示范与改写")
        lines.append("")
        lines.append(f"错误示范：{s['incorrect']}")
        lines.append("")
        lines.append(f"改写后：{s['revised']}")
        lines.append("")
        lines.append(f"所修规则：{s['pair_rule']}。")
        lines.append("")
        lines.append("### 禁用说法")
        lines.append("")
        for b in s["banned_phrases"]:
            lines.append(f"- {b}")
        lines.append("")
    lines.append("## 八、发布前检查清单")
    lines.append("")
    lines.append("1. 六个场景字段完整性：每个场景包含原则、结构公式、书面版、即时沟通版四件，缺一不发。")
    lines.append("2. 即时沟通版字数：逐条按 NFC 计数不超过 100 字，超长重写而非截断。")
    lines.append("3. 错误示范与改写：每个场景至少 1 对，并注明所修规则。")
    lines.append("4. 活动延期或取消场景：书面版与即时沟通版不出现任何具体金额计算，且写明「具体金额以系统为准」。")
    lines.append("5. 虚构性扫描：全文无真实企业、真实姓名、电话号码、邮箱与外部链接。")
    lines.append("")
    return "\n".join(lines)


def build_csv(data: dict) -> None:
    with open(CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["scenario", "principles", "formula", "written", "im"])
        for s in data["scenarios"]:
            principles = "；".join(s["principles"])
            w.writerow([s["scenario"], principles, s["formula"], s["written"], s["im"]])


def main() -> None:
    data = json.loads(DATA.read_text(encoding="utf-8"))
    names = [s["scenario"] for s in data["scenarios"]]
    assert names == data["scenario_names_verbatim"], "scenario name drift vs order verbatim list"
    for s in data["scenarios"]:
        im = unicodedata.normalize("NFC", s["im"])
        assert len(im) <= 100, f"{s['id']} IM over 100 chars: {len(im)}"
    MD.write_text(build_md(data), encoding="utf-8")
    build_csv(data)
    print(f"written {MD.name} / {CSV.name} scenarios={len(data['scenarios'])}")


if __name__ == "__main__":
    main()
