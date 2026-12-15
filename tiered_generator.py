"""Batch higher-tier proposals built from adjacent lower-tier semantic groups.

This module deliberately keeps nested children and treats every result as a
research proposal.  It does not flatten a 叁/肆 candidate into 壹 roots or
admit a modern Chinese gloss as a formal MetaChinese root.
"""

from pathlib import Path

from wuxing_relations import POLARITY, PROJECTION, RELATION_LABELS, YIN_LABELS, relation

ROOT = Path(__file__).resolve().parent
TIER_VERSION = "0.4.0"


def _projected(domain):
    return PROJECTION.get(domain, domain)


def _yin(a, b):
    pa, pb = POLARITY[a], POLARITY[b]
    if "调和" in (pa, pb):
        return "earth_harmony"
    if pa != pb:
        return "complementary"
    return "same_yin" if pa == "阴" else "same_yang"


def base_units(engine):
    grouped = {}
    for record in [
        *engine.construction_pool(),
        *(r for r in engine.supplemental.pool() if r["status"] == "constructed"),
    ]:
        if record["semantic_issues"]:
            continue
        key = (record["semantic_group_id"], record.get("reading", "target"))
        grouped.setdefault(key, record)
    units = []
    for index, record in enumerate(grouped.values(), 1):
        units.append(
            {
                "unit_id": f"R2-{index:04d}",
                "tier": "贰",
                "semantic_group_id": record["semantic_group_id"],
                "reading": record.get("reading", "target"),
                "sequence": record["sequence"],
                "display": record["display"],
                "meaning": record["meaning"],
                "meta_class": record["meta_class"],
                "semantic_key": record["semantic_key"],
                "construction": record["construction"],
                "bindings": record["bindings"],
                "open_parameters": record["open_parameters"],
                "search_terms": record.get("search_terms", []),
                "output_domain": record["theory"]["output_domain"],
                "theory": record["theory"],
            }
        )
    return units


def lower_leaf_ids(unit):
    if unit.get("children"):
        return [identity for child in unit["children"] for identity in lower_leaf_ids(child)]
    return [unit["unit_id"]]


def combine_units(*units, tier="叁"):
    expected_child_tier = {"叁": "贰", "肆": "叁"}.get(tier)
    if (
        not expected_child_tier
        or not 2 <= len(units) <= 4
        or any(u["tier"] != expected_child_tier for u in units)
    ):
        raise ValueError("高层组合必须使用2–4个同一直接前级的构件。")
    if len({u["unit_id"] for u in units}) != len(units):
        raise ValueError("同一前级语义组不能在本候选中重复。")
    head = units[-1]
    edges = []
    for unit in units[:-1]:
        a, b = unit["output_domain"], head["output_domain"]
        if a not in POLARITY or b not in POLARITY:
            edges.append(
                {
                    "source_child": unit["unit_id"],
                    "target_child": head["unit_id"],
                    "source_domain": a,
                    "target_domain": b,
                    "relation": "unassigned",
                    "relation_label": "元素联系待定",
                    "yin_yang": "unassigned",
                    "yin_yang_label": "未强配阴阳",
                    "luminary_projection_used": False,
                }
            )
            continue
        pa, pb = _projected(a), _projected(b)
        edge_relation = relation(pa, pb)
        yin = _yin(a, b)
        edges.append(
            {
                "source_child": unit["unit_id"],
                "target_child": head["unit_id"],
                "source_domain": a,
                "target_domain": b,
                "projected_source": pa,
                "projected_target": pb,
                "relation": edge_relation,
                "relation_label": RELATION_LABELS[edge_relation],
                "yin_yang": yin,
                "yin_yang_label": YIN_LABELS[yin],
                "luminary_projection_used": a in PROJECTION or b in PROJECTION,
            }
        )
    children = list(units)
    leaves = [identity for unit in children for identity in lower_leaf_ids(unit)]
    repeated = len(leaves) - len(set(leaves))
    warnings = [
        {
            "code": "cross_child_roles_unbound",
            "reason": "目前只有直接前级组成，尚未定义跨构件的角色同指、事件联系及作用域。",
        }
    ]
    if repeated:
        warnings.append(
            {
                "code": "repeated_lower_semantic_unit",
                "repeated_count": repeated,
                "reason": "不同子树复用了同一下层语义单元；重复不自动构成新义，须逐项核验贡献。",
            }
        )
    if any(u.get("status") == "higher_tier_research_proposal" for u in children):
        warnings.append(
            {
                "code": "unreviewed_child_semantics",
                "reason": "含尚未通过语义审读的前级结构，不能靠继续升阶补成已成立的词义。",
            }
        )
    return {
        "unit_id": f"{tier}-" + "-".join(u["unit_id"] for u in units),
        "tier": tier,
        "children": children,
        "child_count": len(children),
        "semantic_warnings": warnings,
        "structure": {
            "category": tier,
            "children": [{"category": u["tier"], "unit_id": u["unit_id"]} for u in children],
        },
        "display": "＋".join(f"({u['display']})" for u in children),
        "meaning_inputs": [u["meaning"] for u in children],
        "meaning": "；".join(u["meaning"] for u in children),
        "meta_class": head["meta_class"],
        "output_domain": head["output_domain"],
        "search_terms": sorted(set().union(*(set(u["search_terms"]) for u in children))),
        "theory": {
            "model": "wuxing-yinyang/1.0",
            "edges": edges,
            "summary": "；".join(
                f"{e['source_child']}→{e['target_child']}：{e['relation_label']}／{e['yin_yang_label']}"
                for e in edges
            ),
            "dependency_status": "higher_tier_proposal",
        },
        "formal_admission": False,
        "status": "higher_tier_research_proposal",
    }
