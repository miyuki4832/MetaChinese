"""Regenerate the public selection guide with Python 3.10+ (standard library only)."""

import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
ROWS = "日月火水木金土"
COLS = "名乍然时则"
SLOTS = [r + c for r in ROWS for c in COLS]
REPO = "https://github.com/miyuki4832/MetaChinese"
INTRO = "最早一批复核记录在 2026 年 11 月 25 日，11 月 29 日第一次填满 35 格，横跨五个日历日。当天保留下来的 26 份矩阵快照，首尾相隔 14 小时 27 分 56 秒。"
TIME = "时间取自本地归档文件的修改时间（UTC+8），可用来比较保存间隔，无法据此计算实际工时或每字用时。这些快照是从研究档案摘录的格位记录，早于公开仓库的提交。"
STEPS = [
    ("11.25", "先查斂、啟、合。以「合」为例，器与盖的构形能否说明人群会合的用法？构形与辞例分开核。"),
    ("11.26", "比较日月五行和赤、白、黑等性质词，区分行名和要填进去的具体词义。"),
    ("11.27", "拆开「合」的会合与接合，检查「名」「乍」用作分类标记时是否额外引入了词义。"),
    ("11.28", "复核「焚」的受事。非林木用例使「用火烧」可以放宽到林地以外。"),
    ("11.29", "02:56:50 的首份矩阵有 21 格。03:13:08 撤回七个名格。14:06:24 首次填满，距首份 11 小时 09 分 34 秒。17:24:46 保存了本组最后一份。"),
    ("12.03", "复核面板更正了待审名单。待审的是「逐」，「黑」已进入通过初审的 24 字名单。"),
]
RULES = [
    ("先固定一个意思", "每格只取一个义项。行是日月五行，列依次是名词、行为、性质、变化和接续关系。同一义项要同时能解释行与列。行属允许重叠，格中字不重复。行列标题仍可单独参与构词。"),
    ("把证据按年代分开", "先定位字形，再找实际使用这个意思的早期辞例，另查它与行的联系。人名、地名和偏旁不能单独证明所选义项。晚出的文化配属只能证明那个年代的解释。"),
    ("拿反例检验选择", "比较旧候选，记录换字丢掉的意思。再尝试用已有的更简单义项来表达它。初审通过仅指本轮没找到无损的拆法，尚须复核年代、行属与独立性。"),
]
STATUS = "选义沿用矩阵 v0.23.9。后续 v0.26.3 就绪集与 v0.26.6 复核面板记录了 24 个通过有限原子性初审的候选，另有 11 个待审。正式壹字根与贰字根均为 0，生产启用 0。"
ATTRIBUTION = "项目作者提出框架、约束与取舍标准，AI 助手据此检索、比较和整理。文献定位包含字库及论文转引，《合集》指《甲骨文合集》。器物释文沿用所列来源，未逐件独立释读原拓。现有材料只支持阶段性判断，不能证明绝对最早或唯一可选。"
CORRECTION = "校记 · 一份研究表在「直」下混入「折」的说明。这里依据木然格单独复核记录和《荀子·劝学》校正。26 份快照中该格始终为「直」。"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def load():
    spec = read(ROOT / "spec/seven_by_five_matrix_review.json")
    revisions = read(DOCS / "versions.json")
    notes = read(DOCS / "notes.json")
    cells = spec["cells"]
    assert [c["row"] + c["column"] for c in cells] == SLOTS
    assert revisions[-1]["version"] == spec["version"] == "0.23.9"
    assert len(revisions) == 26 and len(notes) == len(SLOTS)
    assert sum(n["review"] == "bounded" for n in notes) == 24
    assert "".join(c["character"] for c in cells) == revisions[-1]["grid"]
    stamps = [datetime.fromisoformat(v["modified"]) for v in revisions]
    assert stamps == sorted(stamps)
    assert (stamps[-1] - stamps[0]).total_seconds() == 52076
    assert next(v["version"] for v in revisions if "·" not in v["grid"]) == "0.23.0"
    for i, version in enumerate(revisions):
        grid = version["grid"]
        assert len(grid) == len(SLOTS)
        version["count"] = len(grid) - grid.count("·")
        if i == 0:
            version["changes"] = "首份快照"
        else:
            diffs = [f"{pos} {x}→{y}" for pos, x, y in zip(SLOTS, revisions[i-1]["grid"], grid) if x != y]
            version["changes"] = "，".join(diffs) or "字位未变"
    for i, (cell, note) in enumerate(zip(cells, notes)):
        assert cell["character"] == note["character"] and cell["status"] == "provisional"
        assert note["review"] in {"bounded", "open"}
        if "reference" in note:
            assert note["reference"][1].startswith("https://")
        note["slot"] = SLOTS[i]
        note["sense"] = cell["single_selected_sense"]
        note["history"] = [[v["version"], v["grid"][i]] for j, v in enumerate(revisions)
                           if not j or revisions[j-1]["grid"][i] != v["grid"][i]]
    return notes, revisions


def markdown(notes, revisions):
    lines = [
        "# 这 35 个字是怎么选出来的？", INTRO, TIME,
        "A record of 35 provisional choices across 26 archived matrices. File times show the span between saves, not working hours. Twenty-four candidates passed a limited decomposition review. None has formal admission.",
        "**为什么选「耳」？** 水行名词格先填「水」，撤回后试了「泉」，后来才换成「耳」。[看这一格的得失](#耳) · [查看全部版本](#版本记录) · [原始选义](../spec/seven_by_five_matrix_review.json)",
        "## 选择规则", *[f"**{k}**　{v}" for k, v in RULES], STATUS, ATTRIBUTION, CORRECTION,
        "## 时间线", *[f"- **{k}**　{v}" for k, v in STEPS],
        "## 选字表", "点击字可跳转。○ 为待审，其他字通过了有限初审。", "| 行 | 名 | 乍 | 然 | 时 | 则 |\n|---|---|---|---|---|---|\n" +
        "\n".join("| " + row + " | " + " | ".join(
            f"[{n['character']}](#{n['character']})" + (" ○" if n["review"] == "open" else "")
            for n in notes[i*5:i*5+5]) + " |" for i, row in enumerate(ROWS)),
        "下列履历仅列首份快照与字位变动，空位用「·」表示。版本之间即使格位未动，用例和定义也可能有修订。",
    ]
    for n in notes:
        status = "待审" if n["review"] == "open" else "有限初审通过"
        history = " → ".join(f"{ch} (v{version})" for version, ch in n["history"])
        lines.extend([f"### {n['character']}", f"**{n['slot']} · {n['gloss']} · {status}**　{history}",
                      n["sense"], "**用例**　" + n["evidence"], "**取舍**　" + n["choice"], "**反例与边界**　" + n["boundary"]])
        if "reference" in n:
            label, href = n["reference"]
            lines.append(f"[{label}]({href})")
        lines.append("[回到选字表](#选字表)")
    lines.extend(["## 版本记录", TIME, "下表时间均为 2026 年 11 月 29 日。首尾同字不代表中间未经撤换。空位记作「·」。",
                  "| 版本 | 保存时间 | 已填 | 与前版字位差异 |\n|---|---|---:|---|\n" +
                  "\n".join(f"| {v['version']} | {v['modified'][11:19]} | {v['count']} | {v['changes']} |" for v in revisions),
                  "[快照简表](versions.json) · [逐字说明](notes.json) · [贡献勘误](../CONTRIBUTING.md)",
                  "简表的 grid 按日月火水木金土逐行排列，每行依次为名乍然时则。第 16 位就是水名。克隆仓库后运行 `python build_selection.py` 可重建本文和交互页。"])
    return "\n\n".join(lines) + "\n"


def render(notes, revisions):
    payload = json.dumps(dict(notes=notes, versions=revisions), ensure_ascii=False).replace("<", "\\u003c")
    values = dict(repo=REPO, data=payload, intro=INTRO, time=TIME, status=STATUS, attribution=ATTRIBUTION, correction=CORRECTION,
                  rules="".join(f"<div><h3>{key}</h3><p>{s}</p></div>" for key, s in RULES),
                  steps="".join(f"<li><time>{date}</time><span>{s}</span></li>" for date, s in STEPS))
    page = (ROOT / "selection.html.in").read_text(encoding="utf-8")
    for k, val in values.items():
        page = page.replace("{{" + k + "}}", val)
    return page


if __name__ == "__main__":
    records = load()
    (DOCS / "README.md").write_text(markdown(*records), encoding="utf-8", newline="\n")
    (DOCS / "index.html").write_text(render(*records), encoding="utf-8", newline="\n")
