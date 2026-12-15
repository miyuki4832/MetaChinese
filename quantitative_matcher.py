"""Semantic features used by the supplemental input rules."""

import hashlib
import json


def digest(value):
    return hashlib.sha256(
        json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def target_profile(row, spec):
    features = {}
    roots = spec["root_concepts"]

    def add(role, concept, weight=None):
        features[role + ":" + concept] = weight or spec["concepts"][concept]["weight"]

    def lexical(character, role="event"):
        concept = roots.get(character)
        if not concept:
            raise ValueError("匹配器尚未定义此根的特征。")
        add(role, concept)
        if character in "熯焚":
            add("source", "fire")
        if character == "炙":
            add("source", "thermal")
        if character == "涉":
            add("domain", "water")
        if character == "用":
            add("patient", "tool")
        if character == "朏":
            add("subject", "moon")

    def visit(key):
        kind = key[0]
        if kind == "time":
            visit(key[2])
            add("time", roots[key[1]])
        elif kind == "lexical":
            lexical(key[1])
        elif kind == "properties":
            for char in key[1]:
                add("bearer.property", roots[char])
        elif kind == "noun":
            add("entity", roots[key[1]])
            for char in key[2]:
                add("bearer.property", roots[char])
        elif kind == "patient_properties":
            lexical(key[1])
            for char in key[2]:
                add("patient.property", roots[char])
        elif kind in ("visual_target", "located_subject"):
            visit(key[1])
            entity = {
                k: v
                for k, v in features.items()
                if k.startswith("entity:") or k.startswith("bearer.property:")
            }
            for name, weight in entity.items():
                del features[name]
                role, concept = name.split(":", 1)
                add(
                    ("target" if kind == "visual_target" else "subject")
                    + (".property" if ".property" in role else ".entity"),
                    concept,
                    weight,
                )
            add("event", "look" if kind == "visual_target" else "located")
        elif kind == "cessation":
            visit(key[1])
            for name in list(features):
                if name.startswith("event:"):
                    features["process:" + name.split(":", 1)[1]] = features.pop(name)
            add("event", "stop")
        elif kind == "exposure_drying":
            add("event", "dry")
            add("source", "fire")
            add("manner", "expose")
        elif kind == "mountain_goal":
            add("event", "reach")
            add("goal.entity", "mountain")
        elif kind == "mountain_path_arrival":
            add("event", "reach")
            add("path.entity", "mountain")
        elif kind == "sensory_channel":
            add("event", "listen")
            add("channel", "ear", 1)
        else:
            raise ValueError("本构式尚无可计算的特征合同。")

    visit(row["semantic_key"])
    category = (
        "event"
        if any(k.startswith("event:") for k in features)
        else ("nominal" if any(k.startswith("entity:") for k in features) else "property")
    )
    return {
        "features": features,
        "semantic_type": category,
        "meaning": row["meaning"],
        "semantic_key": row["semantic_key"],
        "bindings": row["bindings"],
        "open_parameters": row["open_parameters"],
        "structure": row["structure"],
        "scope_note": "特征用于排序；完整根义、角色约束及辖域以随附原组成合同为准。",
    }
