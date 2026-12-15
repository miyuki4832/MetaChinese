"""Restore the author's seven lexical and five functional composition inputs."""

import hashlib
import itertools
import json
from pathlib import Path

from quantitative_matcher import digest, target_profile

SPEC_PATH = "spec/supplemental_research_inputs.json"


class SupplementalInputs:
    def __init__(self, engine):
        self.engine = engine
        self.root = engine.root
        self.raw = (self.root / SPEC_PATH).read_bytes()
        self.spec = json.loads(self.raw)
        source = json.loads((self.root / self.spec["lexical_source"]).read_bytes())
        self.roots = {}
        for char, sense in self.spec["lexical_senses"].items():
            record = next(
                r for r in source["ontology"] if r["sense_id"] == sense and r["label"] == char
            )
            self.roots[char] = {
                "character": char,
                "root_id": record["primitive_id"],
                "sense_id": sense,
                "single_selected_sense": record["working_definition"],
                "exclusions": record["exclusions"],
                "meta_class": "N",
                "row": char,
                "column": None,
                "inventory_kind": "restored_lexical_input",
                "source": {"path": self.spec["lexical_source"], "sense_id": sense},
                "formal_admission": False,
            }
        independent = json.loads((self.root / self.spec["functional_sources"][0]).read_bytes())
        markers = json.loads((self.root / self.spec["functional_sources"][1]).read_bytes())
        for char, cls in self.spec["functions"].items():
            record = next(
                (r for r in independent["selected_functional_roots"] if r["character"] == char),
                None,
            )
            if record:
                meaning = record["single_design_function"]
                identity = record["functional_root_id"]
                path = self.spec["functional_sources"][0]
            else:
                record = next(r for r in markers["markers"] if r["character"] == char)
                meaning = record["function"]
                identity = record["marker_id"]
                path = self.spec["functional_sources"][1]
            self.roots[char] = {
                "character": char,
                "root_id": identity,
                "single_selected_sense": meaning,
                "meta_class": cls,
                "row": None,
                "column": char,
                "inventory_kind": "restored_functional_input",
                "source": {"path": path, "record_id": identity},
                "formal_admission": False,
            }
        self._pool = None
        self._metadata = None

    def metadata(self):
        if self._metadata is not None:
            return self._metadata
        paths = [SPEC_PATH, self.spec["lexical_source"], *self.spec["functional_sources"]]
        self._metadata = {
            "version": self.spec["version"],
            "authority": self.spec["authority"],
            "source_sha256": {
                path: hashlib.sha256((self.root / path).read_bytes()).hexdigest() for path in paths
            },
            "algorithm_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "matrix_cells": len(self.engine.roots),
            "additional_inputs": len(self.roots),
            "available_inputs": len(self.engine.roots) + len(self.roots),
            "policies": self.spec["policies"],
        }
        return self._metadata

    def _node(self, chars):
        from research_generator import PHYSICAL_NOUNS, PROPERTIES

        if not chars:
            return None
        if len(chars) == 1:
            c = chars[0]
            if c in self.spec["lexical_senses"]:
                return {
                    "semantic_key": ["noun", c, []],
                    "meaning": self.spec["lexical_labels"][c],
                    "semantic_type": "nominal",
                    "meta_class": "N",
                    "search_terms": [self.spec["lexical_concepts"][c]],
                    "bindings": [],
                    "open_parameters": [],
                    "status": "constructed",
                }
            if c in PROPERTIES:
                return {
                    "semantic_key": ["properties", [c]],
                    "meaning": PROPERTIES[c],
                    "semantic_type": "property",
                    "meta_class": "Adj",
                    "search_terms": self.engine._terms(c),
                    "bindings": [],
                    "open_parameters": ["性质承载者及范围"],
                    "status": "constructed",
                }
            if c in PHYSICAL_NOUNS:
                row = self.engine._noun(chars)
                return {
                    **row,
                    "semantic_type": "nominal",
                    "meta_class": "N",
                    "status": "constructed",
                }
            if c in self.engine.roots and self.engine.roots[c]["meta_class"] in (
                "V",
                "Tra",
                "Conn",
            ):
                row = self.engine._event(chars)
                return {
                    **row,
                    "semantic_type": "event",
                    "meta_class": self.engine.roots[c]["meta_class"],
                    "status": "constructed",
                }
            return None
        if not set(chars) & set(self.roots):
            row = self.engine.compose("".join(chars))
            # Only inherit semantic content. The outer direct-child sequence,
            # function marker, head and structure must never be overwritten by
            # the inner expression's shorter tree.
            if row["status"] != "constructed":
                return {key: row[key] for key in ("status", "reason")}
            return {
                **{
                    key: row[key]
                    for key in (
                        "status",
                        "semantic_key",
                        "meaning",
                        "meta_class",
                        "search_terms",
                        "bindings",
                        "open_parameters",
                    )
                },
                "semantic_type": target_profile(row, self._base_spec())["semantic_type"],
            }
        if chars[0] in "旦夕":
            inner = self._node(chars[1:])
            if not inner or inner["status"] != "constructed" or inner["semantic_type"] != "event":
                return None
            return {
                **inner,
                "semantic_key": ["time", chars[0], inner["semantic_key"]],
                "meaning": ("在天明时段：" if chars[0] == "旦" else "在傍晚时段：")
                + inner["meaning"],
                "search_terms": inner["search_terms"] + self.engine._terms(chars[0]),
            }
        if chars[-1] in "名乍然":
            inner = self._node(chars[:-1])
            if not inner or inner["status"] not in ("constructed", "parameterized"):
                return inner
            cls = self.spec["functions"][chars[-1]]
            needed = {"N": "nominal", "V": "event", "Adj": "property"}[cls]
            valid = inner["semantic_type"] == needed and inner["status"] == "constructed"
            return {
                **inner,
                "semantic_key": ["class_declaration", chars[-1], inner["semantic_key"]],
                "meta_class": cls,
                "semantic_type": needed,
                "status": "constructed" if valid else "parameterized",
                "meaning": inner["meaning"] + "【明确为" + cls + "用法】",
                "bindings": inner["bindings"]
                + ["类别声明不新增动作、承载者、参与者指称或派生词义。"],
                "open_parameters": inner["open_parameters"]
                + ([] if valid else ["须明确该内容对应的" + cls + "用义及论元／指称中心"]),
            }
        if chars[-1] == "时":
            core = chars[:-1]
            subject = None
            if len(core) == 3:
                subject = self._node(core[:1])
                core = core[1:]
            if len(core) != 2 or any(c not in PROPERTIES for c in core) or core[0] == core[1]:
                return None
            if subject and subject["semantic_type"] != "nominal":
                return None
            return {
                "semantic_key": [
                    "explicit_transition",
                    subject["semantic_key"] if subject else None,
                    *core,
                ],
                "meaning": (subject["meaning"] if subject else "同一承载者")
                + "由"
                + PROPERTIES[core[0]]
                + "转为"
                + PROPERTIES[core[1]],
                "meta_class": "Tra",
                "semantic_type": "event",
                "status": "parameterized",
                "search_terms": sum((self.engine._terms(c) for c in core), []),
                "bindings": ["起始性质与目标性质分属同一承载者的两个阶段，不在同一阶段合取。"],
                "open_parameters": ["明示转化过程", "明示时间范围"]
                + ([] if subject else ["同一承载者"]),
            }
        if chars[-1] == "则" and len(chars) == 3:
            left, right = self._node(chars[:1]), self._node(chars[1:2])
            if not left or not right:
                return None
            return {
                "semantic_key": ["explicit_relation", left["semantic_key"], right["semantic_key"]],
                "meaning": left["meaning"] + "与" + right["meaning"] + "的连接关系【关系待指定】",
                "meta_class": "Conn",
                "semantic_type": "relation",
                "status": "parameterized",
                "search_terms": [],
                "bindings": ["左右输入保持顺序；不默认因果、条件、并列或蕴涵。"],
                "open_parameters": [
                    "已登记连接关系ID",
                    "关系作用域",
                    "左右输入在该关系中的角色及顺序",
                ],
            }
        if chars[-1] in "視才" or chars[-1] in self.spec["patient_heads"]:
            inner = self._node(chars[:-1])
            head = chars[-1]
            if not inner or inner["status"] != "constructed" or inner["semantic_type"] != "nominal":
                return None
            if head in "視才":
                return {
                    **inner,
                    "semantic_key": [
                        "visual_target" if head == "視" else "located_subject",
                        inner["semantic_key"],
                    ],
                    "meaning": ("察看" + inner["meaning"])
                    if head == "視"
                    else inner["meaning"] + "位于指定地点",
                    "semantic_type": "event",
                    "meta_class": self.engine.roots[head]["meta_class"],
                    "search_terms": inner["search_terms"] + self.engine._terms(head),
                    "bindings": inner["bindings"]
                    + [
                        "名词指定察看目标。" if head == "視" else "名词指定被定位者，不同时作地点。"
                    ],
                    "open_parameters": inner["open_parameters"]
                    + (["施视者及察看目标范围"] if head == "視" else ["明确地点及评价时段"]),
                }
            noun = inner["semantic_key"]
            if noun[0] != "noun":
                return None
            if head == "埶" and noun[1] != "木":
                return None
            return {
                **inner,
                "semantic_key": ["patient_entity", head, noun],
                "meaning": self.engine.roots[head]["single_selected_sense"]
                + "【同一受事："
                + inner["meaning"]
                + "】",
                "semantic_type": "event",
                "meta_class": self.engine.roots[head]["meta_class"],
                "search_terms": inner["search_terms"] + self.engine._terms(head),
                "bindings": inner["bindings"]
                + ["名词只绑定事件原有受事，不补造工具、热源或施作者。"],
                "open_parameters": inner["open_parameters"]
                + self.engine.roots[head].get("semantic_roles", []),
            }
        if chars[-1] in self.spec["lexical_senses"] and all(c in PROPERTIES for c in chars[:-1]):
            error = self.engine._property_error(chars[:-1])
            if error:
                return {**error, "semantic_type": "nominal", "meta_class": "N"}
            if "利" in chars[:-1]:
                return None
            root = self._node(chars[-1:])
            props = chars[:-1]
            return {
                **root,
                "semantic_key": ["noun", chars[-1], sorted(props)],
                "meaning": "且".join(PROPERTIES[c] for c in props) + "的" + root["meaning"],
                "search_terms": root["search_terms"]
                + sum((self.engine._terms(c) for c in props), []),
                "bindings": [
                    "性质限定同一所指的预定部分、范围和阶段，不推断病理、用途或材料形制。"
                ],
                "open_parameters": ["性质承载范围及评价阶段"],
            }
        return None

    def _base_spec(self):
        return json.loads((self.root / "spec/quantitative_matcher.json").read_bytes())

    def compose(self, chars, reading="target"):
        if reading != "target":
            raise ValueError("这些输入当前使用目标／词头读法。")
        roots = {**self.engine.roots, **self.roots}
        node = self._node(chars)
        status = node.get("status", "constructed") if node else "unsupported"
        result = {
            "sequence": chars,
            "display": "＋".join(chars),
            "head": chars[-1],
            "reading": reading,
            "meta_class": roots[chars[-1]]["meta_class"],
            "elements": [roots[c]["row"] for c in chars],
            "direct_child_count": len(chars),
            "tier": "贰层研究组合",
            "status": status,
            "meaning": None,
            "construction": "supplemental_inputs",
            "bindings": [],
            "open_parameters": [],
            "search_terms": [],
            "single_character": None,
            "formal_admission": False,
            "semantic_issues": [],
            "structure": {
                "category": "贰",
                "children": [{"category": "壹研究", "character": c} for c in chars],
            },
            "mapping_status": "未定单字",
            "reason": "输入可用；当前排列尚需明确各构件间的关系。",
            "supplemental_inputs": self.metadata(),
            "lexical_match_ready": status == "constructed",
        }
        if node:
            result.update(node)
        result["contributions"] = [
            {
                "position": i + 1,
                "root": c,
                "selected_sense": roots[c]["single_selected_sense"],
                "status": "保留原词义／功能",
            }
            for i, c in enumerate(chars)
        ]
        if status in ("constructed", "parameterized"):
            result["semantic_group_id"] = digest([result["meta_class"], result["semantic_key"]])[
                :16
            ]
            result["reason"] = (
                "已有明确组合。"
                if status == "constructed"
                else "已有功能构架；缺失参数随结构保留，补齐后才能按完整义项匹配。"
            )
        result["productivity_status"] = (
            "有明确构式，待单字核验" if status == "constructed" else result["reason"]
        )
        from wuxing_relations import analyze

        if all(roots[c]["row"] is not None for c in chars):
            result["theory"] = analyze(result, roots)
        else:
            result["theory"] = {
                "edges": [],
                "summary": "功能构件未强配元素；按其明确功能组合。",
                "output_domain": roots[chars[-1]]["row"],
            }
        return result

    def pool(self):
        if self._pool is not None:
            return self._pool
        from research_generator import PROPERTIES

        sequences = set()
        nouns = set(self.spec["lexical_senses"])
        for noun in nouns:
            for count in (0, 1, 2):
                for props in itertools.permutations(PROPERTIES, count):
                    core = "".join(props) + noun
                    if len(core) > 1:
                        sequences.add(core)
                    for event in ["視", "才", *self.spec["patient_heads"]]:
                        if len(core) < 4:
                            sequences.add(core + event)
                        if len(core) < 3:
                            sequences.update(time + core + event for time in "旦夕")
                    if len(core) < 4:
                        sequences.update(core + marker for marker in "名乍然")
        for row in self.engine.construction_pool():
            if len(row["sequence"]) < 4:
                sequences.update("".join(row["sequence"]) + marker for marker in "名乍然")
        for char in self.engine.roots:
            sequences.update(char + marker for marker in "名乍然")
        for left, right in itertools.permutations(PROPERTIES, 2):
            sequences.add(left + right + "时")
            sequences.update(noun + left + right + "时" for noun in nouns)
        sequences.update(left + right + "则" for left in nouns for right in nouns if left != right)
        self._pool = [
            row
            for sequence in sorted(sequences, key=lambda s: (len(s), s))
            for row in [self.compose(list(sequence))]
            if row["status"] in ("constructed", "parameterized")
        ]
        return self._pool
