"""Directed five-phase relations over root domains; luminary projection is explicit."""

SHENG = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}
POLARITY = {"日": "阳", "月": "阴", "木": "阳", "火": "阳", "土": "调和", "金": "阴", "水": "阴"}
STAGE = {
    "日": "阳",
    "月": "阴",
    "木": "少阳",
    "火": "太阳",
    "土": "调和",
    "金": "少阴",
    "水": "太阴",
}
PROJECTION = {"日": "火", "月": "水"}
RELATION_LABELS = {
    "same": "同属",
    "sheng": "相生",
    "ke": "相克",
    "reverse_sheng": "受生",
    "reverse_ke": "受克",
}
YIN_LABELS = {
    "complementary": "阴阳相配",
    "same_yin": "同阴",
    "same_yang": "同阳",
    "earth_harmony": "土参与调和",
}


def relation(source, target):
    if source == target:
        return "same"
    if SHENG[source] == target:
        return "sheng"
    if KE[source] == target:
        return "ke"
    if SHENG[target] == source:
        return "reverse_sheng"
    if KE[target] == source:
        return "reverse_ke"
    raise ValueError("未知五行关系。")


def dependency_pairs(record):
    """Directions follow the actual construction's modifier/argument-to-head roles."""
    chars = record["sequence"]
    pairs = []

    def visit(start, stop):
        part = chars[start:stop]
        if len(part) < 2:
            return
        if record.get("reading") == "sensory_channel" and part == ["耳", "視"]:
            pairs.append((start, stop - 1, "感官通道指定"))
            return
        if part[0] in "旦夕":
            pairs.append((start, stop - 1, "时段限定"))
            visit(start + 1, stop)
        elif part[-1] in "視才" and len(part) > 2:
            pairs.append((stop - 2, stop - 1, "目标/被定位者绑定"))
            visit(start, stop - 1)
        elif part[-1] == "既":
            pairs.append((stop - 2, stop - 1, "过程止息"))
            visit(start, stop - 1)
        elif "".join(part) == "山行至":
            pairs.extend([(start, start + 1, "路径限定"), (start + 1, start + 2, "同一移行")])
        else:
            pairs.extend((i, stop - 1, "修饰/论元指向词头") for i in range(start, stop - 1))

    visit(0, len(chars))
    return pairs


def analyze(record, roots):
    edges = []
    for i, j, role in dependency_pairs(record):
        left, right = record["sequence"][i], record["sequence"][j]
        a, b = roots[left]["row"], roots[right]["row"]
        pa, pb = PROJECTION.get(a, a), PROJECTION.get(b, b)
        rel = relation(pa, pb)
        ya, yb = POLARITY[a], POLARITY[b]
        yin = (
            "earth_harmony"
            if "调和" in (ya, yb)
            else ("complementary" if ya != yb else ("same_yin" if ya == "阴" else "same_yang"))
        )
        direction = (
            pa + "生" + pb
            if rel == "sheng"
            else pa + "克" + pb
            if rel == "ke"
            else pb + "生" + pa
            if rel == "reverse_sheng"
            else pb + "克" + pa
            if rel == "reverse_ke"
            else pa + "同属" + pb
        )
        edges.append(
            {
                "source_position": i + 1,
                "target_position": j + 1,
                "source_root": left,
                "target_root": right,
                "source_domain": a,
                "target_domain": b,
                "projected_source": pa,
                "projected_target": pb,
                "luminary_projection_used": a in PROJECTION or b in PROJECTION,
                "role": role,
                "relation": rel,
                "relation_label": RELATION_LABELS[rel],
                "direction": direction,
                "yin_yang": yin,
                "yin_yang_label": YIN_LABELS[yin],
                "source_polarity": STAGE[a],
                "target_polarity": STAGE[b],
            }
        )
    return {
        "model": "wuxing-yinyang/1.0",
        "edges": edges,
        "summary": "；".join(
            e["source_root"]
            + "→"
            + e["target_root"]
            + "："
            + e["relation_label"]
            + "（"
            + e["direction"]
            + "）／"
            + e["yin_yang_label"]
            for e in edges
        ),
        "dependency_status": "explicit_construction"
        if record["status"] == "constructed"
        else "provisional_structure_without_semantic_contract",
        "domain_policy": "采用各根研究表中的归属，不按偏旁或字面重新归类。日月仍为独立行；计算五行关系时显式投影日→火、月→水。",
        "semantic_policy": "相生、相克均可参与构词；它们筛选结构关系，不免费增加工具、因果事件或字根。",
        "output_domain": roots[record["head"]]["row"],
        "output_domain_policy": "末位行属作为本版输出坐标提案；末位词性按作者已定规则。",
    }


def matches(theory, element_filter="", yin_filter=""):
    edges = theory["edges"]
    return (not element_filter or any(e["relation"] == element_filter for e in edges)) and (
        not yin_filter or any(e["yin_yang"] == yin_filter for e in edges)
    )
