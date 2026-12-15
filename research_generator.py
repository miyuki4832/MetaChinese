"""Bounded, explicit constructions over the research matrix, separate from runtime."""

import hashlib
import itertools
import json
import re
import threading
from pathlib import Path

from wuxing_relations import RELATION_LABELS, YIN_LABELS
from wuxing_relations import analyze as analyze_theory
from wuxing_relations import matches as matches_theory

ROOT = Path(__file__).resolve().parent
CLASSES = {"名": "N", "乍": "V", "然": "Adj", "时": "Tra", "则": "Conn"}
COLORS = {"白": "白色", "赤": "红色", "黑": "黑色", "黃": "黄色"}
NAMES = {
    "旦": "天明时段",
    "夕": "傍晚时段",
    "舌": "舌",
    "耳": "耳",
    "目": "眼",
    "自": "鼻",
    "山": "山",
}
PROPERTIES = {**COLORS, "杲": "明亮", "直": "不弯曲", "利": "刃口锋利"}
PHYSICAL_NOUNS = set("舌耳目自山")
DEMO = [
    "赤舌",
    "黑目",
    "白自",
    "黃山",
    "旦行",
    "夕退",
    "杲白",
    "炙熯",
    "熯既",
    "旦炙熯",
    "夕熯既",
    "旦山行至",
]
SEARCH_HINTS = {
    "炙熯": ["dry", "fire", "roast"],
    "熯既": ["dry", "stop"],
    "杲白": ["bright", "white"],
    "旦行": ["dawn", "travel"],
    "夕退": ["evening", "retreat"],
}
VERSION = "1.3.0"
PHASE_INPUTS = set("行退焚涉折取埶熯")
PATIENT_HEADS = set("焚折取埶熯易")
RULES = {
    "properties": "同承载者性质合取",
    "noun_properties": "性质限定名词",
    "time": "时段限定末位事件或关系",
    "cessation": "已有过程止息",
    "visual_target": "名词指定察看目标",
    "located_subject": "名词指定位于者",
    "mountain_goal": "山作为到达目标",
    "mountain_path": "山限定移行路径",
    "exposure_drying": "曝烤方式与火致干的同事件绑定",
    "patient_properties": "性质限定末位事件已有受事",
    "sensory_channel": "感官器官指定察知通道",
}


class ResearchGenerator:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        matrix = json.loads(
            (self.root / "spec/seven_by_five_matrix_review.json").read_text(encoding="utf-8-sig")
        )
        self.version = matrix["version"]
        self.roots = {
            c["character"]: {**c, "meta_class": CLASSES[c["column"]]} for c in matrix["cells"]
        }
        if len(self.roots) != 35 or len(matrix["cells"]) != 35:
            raise ValueError("研究表应为35个不同字。")
        from supplemental_research_inputs import SupplementalInputs

        self.supplemental = SupplementalInputs(self)
        self.input_roots = {**self.roots, **self.supplemental.roots}
        self._pool = None
        self._pool_lock = threading.RLock()
        sensory_path = self.root / "spec/sensory_channel_construction.json"
        self.sensory_model = (
            json.loads(sensory_path.read_text(encoding="utf-8")) if sensory_path.exists() else None
        )
        closure_path = self.root / "spec/process_closure_construction.json"
        self.process_closure_model = (
            json.loads(closure_path.read_text(encoding="utf-8")) if closure_path.exists() else None
        )
        if self.process_closure_model and (
            set(self.process_closure_model["phase_heads"]) != PHASE_INPUTS
            or not set(self.process_closure_model["new_base_heads"]) <= PHASE_INPUTS & PATIENT_HEADS
            or self.process_closure_model["max_direct_children"] != 4
        ):
            raise ValueError("过程闭包必须保持既有过程头、受事框架及四个直接构件边界。")

    def construction_provenance(self):
        return {
            "version": VERSION,
            "engine_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "process_closure_sha256": hashlib.sha256(
                json.dumps(
                    self.process_closure_model,
                    ensure_ascii=False,
                    sort_keys=True,
                    separators=(",", ":"),
                ).encode()
            ).hexdigest(),
        }

    def parse(self, sequence):
        if not isinstance(sequence, str) or len(sequence) > 40:
            raise ValueError("请输入2–4个研究根字。")
        chars = list(re.sub(r"[\s+＋,，]", "", sequence))
        if not 2 <= len(chars) <= 4:
            raise ValueError("贰层组合须有2–4个直接壹层构件。")
        if any(c not in self.input_roots for c in chars):
            raise ValueError("含当前47项研究输入以外的字，不能当作壹层输入。")
        return chars

    def compose(self, sequence, reading="target"):
        chars = self.parse(sequence)
        if any(c in self.supplemental.roots for c in chars):
            return self.supplemental.compose(chars, reading)
        if reading not in ("target", "sensory_channel"):
            raise ValueError("未知构式读法。")
        result = {
            "sequence": chars,
            "display": "＋".join(chars),
            "head": chars[-1],
            "meta_class": self.roots[chars[-1]]["meta_class"],
            "elements": [self.roots[c]["row"] for c in chars],
            "direct_child_count": len(chars),
            "tier": "贰层研究组合",
            "status": "unsupported",
            "meaning": None,
            "construction": None,
            "bindings": [],
            "open_parameters": [],
            "search_terms": [],
            "single_character": None,
            "formal_admission": False,
            "mapping_status": "未定单字",
            "reason": "",
        }
        result["structure"] = {
            "category": "贰",
            "children": [{"category": "壹研究", "character": c} for c in chars],
        }
        result["reading"] = reading
        interpretation = (
            self._sensory_interpret(chars)
            if reading == "sensory_channel"
            else self._interpret(chars)
        )
        if reading == "sensory_channel" and not interpretation:
            raise ValueError(
                "该序列不符合已登记的感官通道构式；检查通道根、視关系根及2–4个直接构件限制。"
            )
        if interpretation and interpretation.get("status") in ("conflict", "unsupported"):
            result.update(interpretation)
        elif interpretation:
            self._accept(
                result,
                interpretation["construction"],
                interpretation["meaning"],
                interpretation["bindings"],
                interpretation["open_parameters"],
            )
            result.update(
                {
                    k: v
                    for k, v in interpretation.items()
                    if k not in ("bindings", "open_parameters")
                }
            )
        else:
            result["reason"] = (
                "当前尚无保存各根意义及角色的明确构式；末位词性可读不等于已生成词义。"
            )
        result["semantic_issues"] = (
            interpretation.get("semantic_issues", []) if interpretation else []
        )
        result["contributions"] = [
            {
                "position": i + 1,
                "root": c,
                "selected_sense": self.roots[c]["single_selected_sense"],
                "status": "构式保留（不等于已证最小）",
            }
            for i, c in enumerate(chars)
        ]
        if reading == "sensory_channel":
            channel_position = next(
                i for i, c in enumerate(chars) if c in self.sensory_model["channels"]
            )
            result["contributions"][channel_position]["status"] = "指定感官通道；不作察看目标"
            result["contributions"][channel_position + 1]["status"] = (
                "关系框架保留；视觉通道由首根显式替换"
            )
        for issue in result["semantic_issues"]:
            for position in issue.get("positions", []):
                result["contributions"][position - 1]["status"] = issue["label"]
        if result["status"] == "constructed":
            payload = [result["meta_class"], result["semantic_key"]]
            result["semantic_group_id"] = hashlib.sha256(
                json.dumps(payload, ensure_ascii=False, sort_keys=True).encode()
            ).hexdigest()[:16]
            result["search_terms"] = SEARCH_HINTS.get("".join(chars), result["search_terms"])
        else:
            result["contributions"] = []
        result["productivity_status"] = (
            ("语义重复待处理" if result["semantic_issues"] else "有明确构式，待单字核验")
            if result["status"] == "constructed"
            else "未形成可用组合"
        )
        result["theory"] = analyze_theory(result, self.roots)
        return result

    def _sensory_interpret(self, chars):
        if not self.sensory_model:
            return None
        temporal = chars[0] if chars[0] in "旦夕" else None
        core = chars[1:] if temporal else chars
        cessation = core[-1] == "既"
        core = core[:-1] if cessation else core
        if len(core) != 2 or core[1] != "視" or core[0] not in self.sensory_model["channels"]:
            return None
        channel = self.sensory_model["channels"][core[0]]
        meaning = channel["meaning"]
        key = ["sensory_channel", core[0], "視", "active_attention_not_success"]
        if cessation:
            meaning = "先前已在进行的主动倾听过程止息"
            key = ["cessation", key]
        if temporal:
            meaning = "在" + NAMES[temporal] + "：" + meaning
            key = ["time", temporal, key]
        result = self._expression(
            "sensory_channel",
            meaning,
            key,
            [
                "首根器官在此构式中指定感官通道，不作被观看目标。",
                "視保留主动投入注意及指向目标的关系框架；它的视觉通道在本构式中显式替换。",
                "原35表中視的单独视觉义保留；此项是感官转换构式，不是假称原词义已经泛化。",
                "不保证成功知觉、辨认或知道；不将倾听自动等同NSM HEAR。",
            ],
            ["感知主体A", "指定感官目标T", "明确感官注意阶段"]
            + (["先前倾听过程E", "止息阶段"] if cessation else [])
            + (["指定时段I"] if temporal else []),
            channel["english_hints"]
            + (["stop"] if cessation else [])
            + (self._terms(temporal) if temporal else []),
        )
        if cessation:
            result["bindings"] += [
                "既作用于先前已在进行的主动倾听；该片段不再继续，不推出声源停止、听力丧失或从未听见。"
            ]
        if temporal:
            result["bindings"] += [
                "时段只限定最外层评价阶段；若末位是既则限定止息，倾听可更早开始。"
            ]
        result["semantic_transform"] = {
            "operation": "explicit_channel_override",
            "channel_root": core[0],
            "source_channel": "视觉",
            "target_channel": channel["channel"],
            "preserved_frame": self.sensory_model["preserved"],
            "overridden_feature": "視的视觉通道",
            "nsm_equivalence": "not_established",
        }
        return result

    @staticmethod
    def _expression(rule, meaning, key, bindings, parameters, terms, issues=None):
        return {
            "construction": rule,
            "meaning": meaning,
            "semantic_key": key,
            "bindings": bindings,
            "open_parameters": list(dict.fromkeys(parameters)),
            "search_terms": list(dict.fromkeys(terms)),
            "semantic_issues": issues or [],
        }

    @staticmethod
    def _property_error(properties):
        if len(properties) != len(set(properties)):
            return {
                "status": "unsupported",
                "reason": "同一承载范围重复同一性质，不增加语义；不另计新根。",
            }
        if len(set(properties) & COLORS.keys()) > 1:
            return {
                "status": "conflict",
                "reason": "同一时间、同一承载范围的不同基本色发生冲突；不能暗加分区或先后。",
            }
        return None

    def _noun(self, chars):
        if (
            not chars
            or chars[-1] not in PHYSICAL_NOUNS
            or any(c not in PROPERTIES for c in chars[:-1])
        ):
            return None
        props, n = chars[:-1], chars[-1]
        error = self._property_error(props)
        if error:
            return error
        if "利" in props:
            return {
                "status": "unsupported",
                "reason": "利须有刃口承载者；此名根未提供刃口，不能偷补部件或转喻。",
            }
        return self._expression(
            "noun_properties",
            ("且".join(PROPERTIES[c] for c in props) + "的" if props else "") + NAMES[n],
            ["noun", n, sorted(props)],
            ["各性质限定同一名词所指的预定范围；不增加病因、用途、专名或部件根。"],
            ["性质承载的预定部分/可见范围"] if props else [],
            sum((self._terms(c) for c in chars), []),
        )

    def _event(self, chars):
        if len(chars) == 1 and self.roots[chars[0]]["meta_class"] in ("V", "Tra", "Conn"):
            c = self.roots[chars[0]]
            return self._expression(
                "lexical_event",
                c["single_selected_sense"],
                ["lexical", chars[0]],
                [],
                c.get("semantic_roles", []) + ["该词项的参与者及参照", "阶段/体貌"],
                self._terms(chars[0]),
            )
        return self._interpret(chars)

    def _interpret(self, chars):
        key = "".join(chars)
        # Each rule has an explicit role/scope policy; this is not free Chinese juxtaposition.
        if chars[0] in "旦夕":
            if len(chars) < 2:
                return None
            if chars[1] in "旦夕":
                return {
                    "status": "conflict" if chars[0] != chars[1] else "unsupported",
                    "reason": "两个时段同时限定同一评价阶段：天明与傍晚冲突；重复同一时段也不增加新义。不同阶段须另有明确构式。",
                }
            inner = self._event(chars[1:])
            if not inner:
                return None
            if inner.get("status"):
                return inner
            if self.roots[chars[-1]]["meta_class"] not in ("V", "Tra", "Conn"):
                return None
            issues = [
                {**x, "positions": [p + 1 for p in x.get("positions", [])]}
                for x in inner["semantic_issues"]
            ]
            return self._expression(
                "time",
                "在" + NAMES[chars[0]] + "：" + inner["meaning"],
                ["time", chars[0], inner["semantic_key"]],
                inner["bindings"]
                + ["时段限定末位关系阶段；前部过程可更早开始；不暗添先后或原因。"],
                inner["open_parameters"] + ["指定时段I"],
                self._terms(chars[0]) + inner["search_terms"],
                issues,
            )
        if len(chars) >= 2 and all(c in PROPERTIES for c in chars):
            error = self._property_error(chars)
            if error:
                return error
            return self._expression(
                "properties",
                "同一承载范围" + "且".join(PROPERTIES[c] for c in chars),
                ["properties", sorted(chars)],
                ["各性质属于同一对象、同一时间及指定范围；不引入程度、因果或先后。"],
                ["同一性质承载者及范围（有利时须刃口）", "共同评价时段"],
                sum((self._terms(c) for c in chars), []),
            )
        noun = self._noun(chars)
        if noun and len(chars) >= 2:
            return noun
        if (
            len(chars) >= 2
            and chars[-1] in PATIENT_HEADS
            and all(c in PROPERTIES for c in chars[:-1])
        ):
            properties, head = chars[:-1], chars[-1]
            error = self._property_error(properties)
            if error:
                return error
            if "利" in properties and head == "埶":
                return {
                    "status": "unsupported",
                    "reason": "埶的受事须为植物，利须有刃口承载者；当前未核准二者同指，不能将植物叶缘直接补作刃口。",
                }
            return self._expression(
                "patient_properties",
                self.roots[head]["single_selected_sense"]
                + "【受事限定：同一指定范围"
                + "且".join(PROPERTIES[c] for c in properties)
                + "】",
                ["patient_properties", head, sorted(properties)],
                [
                    "性质绑定末位词项本来就要求的同一受事T；不增添新受事，也不将施作者或火源偷作承载者。",
                    "性质在事先指定的评价阶段成立；不推定动作导致该性质、程度加强或全过程保持。",
                    "利只要求同一T的刃口锋利；刃口要求来自利本身，不是新增免费根。",
                ]
                if "利" in properties
                else [
                    "性质绑定末位词项本来就要求的同一受事T；不增添新受事，也不将施作者或火源偷作承载者。",
                    "性质在事先指定的评价阶段成立；不推定动作导致该性质、程度加强或全过程保持。",
                ],
                [
                    "原词项的施作/变化/给付角色",
                    "同一受事T及性质承载范围",
                    "性质评价阶段",
                    "事件阶段/体貌",
                ],
                sum((self._terms(c) for c in chars), []),
            )
        if chars[-1] in "視才" and len(chars) >= 2:
            target = self._noun(chars[:-1])
            if not target:
                return None
            if target.get("status"):
                return target
            if chars[-1] == "視":
                return self._expression(
                    "visual_target",
                    "施视者实际察看" + target["meaning"],
                    ["visual_target", target["semantic_key"]],
                    target["bindings"]
                    + ["名词指定察看目标，不作施视工具或施视者；不保证看见、认出或获知。"],
                    target["open_parameters"] + ["施视者A", "指定目标T", "评价阶段"],
                    target["search_terms"] + ["look"],
                )
            return self._expression(
                "located_subject",
                target["meaning"] + "位于指定地点",
                ["located_subject", target["semantic_key"]],
                target["bindings"] + ["名词指定被定位者；地点由外层给出；不把名词同时当地点。"],
                target["open_parameters"] + ["明确地点G", "评价时段"],
                target["search_terms"] + ["located"],
            )
        if key == "山至":
            return self._expression(
                "mountain_goal",
                "移动者达到作为预定目标的山",
                ["mountain_goal"],
                ["山为到达目标；不额外断言登顶、向上、到山内或走山路。"],
                ["移动者A", "明确哪座山及到达界面G", "阶段/体貌"],
                ["reach", "mountain"],
            )
        if key == "山行至":
            return self._expression(
                "mountain_path",
                "沿明确的山中路径移行并达到预定目标",
                ["mountain_path_arrival"],
                [
                    "行与至是同一移行；山限定路径，不自动作目标。",
                    "A/P/G是外层角色，不能借参数名免费新增根义。",
                ],
                ["移动者A", "山中路径P", "预定目标G", "阶段/体貌"],
                ["mountain", "path", "reach"],
                [
                    {
                        "code": "entailed_motion",
                        "positions": [2],
                        "label": "贡献被至的相关移行前提包含",
                        "explanation": "在本同事件构式中，至已要求相关移行；行不额外增加移动方式或方向。可读，但未产生额外基础区别。",
                    }
                ],
            )
        if key == "炙熯":
            return self._expression(
                "exposure_drying",
                "施作者以曝烤方式使同一受事因火热失湿转干",
                ["exposure_drying"],
                [
                    "炙的A/T/H与熯的施作/受事/火热源按同一事件绑定。",
                    "A建立或执行处置，其效果延续；不要求始终在场；排除未经施设的偶然受热。",
                    "保留曝烤方式；仅升温不够；完成与进行的体貌作用域另设。",
                ],
                ["施作者A", "受事T及指定部分", "火热源H", "阶段/体貌"],
                ["dry", "fire", "roast"],
            )
        if chars[-1] == "既" and len(chars) >= 2:
            base = chars[:-1]
            if len(base) == 1 and base[0] in PHASE_INPUTS:
                process = self._event(base)
            elif "".join(base) == "炙熯":
                process = self._interpret(base)
            elif (
                self.process_closure_model
                and base[-1] in self.process_closure_model["new_base_heads"]
                and all(c in PROPERTIES for c in base[:-1])
            ):
                process = self._event(base)
                if not process:
                    return None
                if process.get("status"):
                    return process
                if (
                    process["construction"]
                    not in self.process_closure_model["new_base_constructions"]
                ):
                    return None
                process = {
                    **process,
                    "bindings": process["bindings"]
                    + [
                        "内层性质的承载范围及预定评价阶段保留；不强制移到停止后，也不推断停止造成该性质。"
                    ],
                }
            else:
                return None
            return self._expression(
                "cessation",
                ("火致干过程" if base == ["熯"] else process["meaning"] + "这一过程") + "止息",
                ["cessation", process["semantic_key"]],
                process["bindings"]
                + [
                    "既作用于已在进行的过程片段；该片段不再继续；不推出已干、熄火或任务完成。",
                    "前项的目标/结果条件在词项中保留；进行、欲、命或中断不自动断言结果已达成。",
                ],
                process["open_parameters"] + ["先前已在进行的同一过程E", "停止阶段/体貌"],
                process["search_terms"] + ["stop"],
            )
        return None

    def construction_pool(self):
        with self._pool_lock:
            if self._pool is not None:
                return self._pool
            sequences = set(DEMO)
            for count in (2, 3, 4):
                sequences.update("".join(p) for p in itertools.permutations(PROPERTIES, count))
            noun_phrases = set(PHYSICAL_NOUNS)
            for count in (1, 2, 3):
                for props in itertools.permutations(PROPERTIES, count):
                    for n in PHYSICAL_NOUNS:
                        noun_phrases.add("".join(props) + n)
            sequences.update(s for s in noun_phrases if len(s) >= 2)
            for phrase in noun_phrases:
                if len(phrase) < 4:
                    sequences.update(phrase + c for c in "視才")
            sequences.update(c + "既" for c in PHASE_INPUTS)
            sequences.update(["炙熯", "炙熯既", "山至", "山行至"])
            for count in (1, 2, 3):
                for props in itertools.permutations(PROPERTIES, count):
                    sequences.update("".join(props) + h for h in PATIENT_HEADS)
            event_bases = set(sequences) | {
                c for c, r in self.roots.items() if r["meta_class"] in ("V", "Tra", "Conn")
            }
            for sequence in event_bases:
                if len(sequence) < 4 and sequence[0] not in "旦夕":
                    sequences.update(t + sequence for t in "旦夕")
            self._pool = [
                r
                for s in sorted(sequences, key=lambda s: (len(s), s))
                if 2 <= len(s) <= 4
                for r in [self.compose(s)]
                if r["status"] == "constructed"
            ]
            if self.sensory_model:
                sensory_sequences = []
                for channel_root in self.sensory_model["channels"]:
                    core = channel_root + "視"
                    sensory_sequences.append(core)
                    sensory_sequences.extend(t + core for t in "旦夕")
                    if "既" in self.roots and len(core) < 4:
                        sensory_sequences.append(core + "既")
                        sensory_sequences.extend(t + core + "既" for t in "旦夕")
                self._pool.extend(
                    self.compose(s, reading="sensory_channel") for s in sensory_sequences
                )
            if self.process_closure_model:
                extensions = set()
                for sequence in sequences:
                    core = sequence[1:] if sequence[0] in "旦夕" else sequence
                    if (
                        len(sequence) < 4
                        and len(core) >= 2
                        and core[-1] in self.process_closure_model["new_base_heads"]
                        and all(c in PROPERTIES for c in core[:-1])
                    ):
                        extensions.add(sequence + "既")
                # Keep existing lower-unit order/IDs, then append the expanded
                # grammar. Every accepted extension remains in the same pool.
                self._pool.extend(
                    r
                    for s in sorted(extensions, key=lambda s: (len(s), s))
                    for r in [self.compose(s)]
                    if r["status"] == "constructed"
                )
            return self._pool

    def coverage(self):
        records = self.construction_pool()
        groups = {}
        for r in records:
            groups.setdefault(r["semantic_group_id"], []).append(r["display"])
        return {
            "by_length": {
                str(n): {
                    "readable_sequences": sum(len(r["sequence"]) == n for r in records),
                    "semantic_groups": len(
                        {r["semantic_group_id"] for r in records if len(r["sequence"]) == n}
                    ),
                }
                for n in (2, 3, 4)
            },
            "equivalent_groups": [
                {"group_id": k, "sequences": v} for k, v in groups.items() if len(v) > 1
            ],
            "redundancy_cases": [r["display"] for r in records if r["semantic_issues"]],
            "scope": "只覆盖已实现构式；合取性质的重排在该构式内可同义，未向全语言加入交换律。不同组合同义不证明壹根同义。",
        }

    @staticmethod
    def _accept(result, construction, meaning, bindings, parameters):
        result.update(
            status="constructed",
            construction=construction,
            meaning=meaning,
            bindings=bindings,
            open_parameters=parameters,
            reason="构式提案可读；单字、同义与时间层仍待分别审查。",
        )

    @staticmethod
    def _terms(c):
        return {
            "赤": ["red"],
            "白": ["white"],
            "黑": ["black"],
            "黃": ["yellow"],
            "杲": ["bright"],
            "直": ["straight"],
            "利": ["sharp"],
            "舌": ["tongue"],
            "目": ["eye"],
            "耳": ["ear"],
            "自": ["nose"],
            "山": ["mountain"],
            "旦": ["dawn"],
            "夕": ["evening"],
            "行": ["travel", "move"],
            "退": ["retreat"],
            "熯": ["dry", "fire"],
            "炙": ["roast", "expose"],
            "既": ["stop"],
            "焚": ["burn", "fire"],
            "涉": ["cross", "water"],
            "折": ["break", "sever"],
            "取": ["take", "acquire"],
            "埶": ["plant"],
            "易": ["give", "receive"],
            "視": ["look"],
            "才": ["located"],
            "至": ["reach", "arrive"],
            "死": ["die", "death"],
            "入": ["enter"],
            "出": ["appear", "visible"],
            "逐": ["chase"],
            "束": ["bind", "tie"],
            "用": ["use", "tool"],
            "朏": ["crescent", "moon"],
        }.get(c, [])

    def batch(
        self,
        mode="examples",
        head_class="",
        offset=0,
        limit=200,
        length=0,
        element_filter="",
        yin_filter="",
        unique=False,
    ):
        if mode not in (
            "examples",
            "pairs",
            "constructions",
            "lexicon",
            "expanded",
        ) or head_class not in ("", *CLASSES.values()):
            raise ValueError("批量模式或词性无效。")
        if (
            type(length) is not int
            or length not in (0, 2, 3, 4)
            or element_filter not in ("", *RELATION_LABELS)
            or yin_filter not in ("", *YIN_LABELS)
            or type(unique) is not bool
        ):
            raise ValueError("根数、五行、阴阳或去重参数无效。")
        if type(offset) is not int or type(limit) is not int or offset < 0 or not 1 <= limit <= 200:
            raise ValueError("批量页限1–200条。")
        if mode == "expanded":
            records = self.supplemental.pool()
        elif mode == "constructions":
            records = self.construction_pool() + self.supplemental.pool()
        elif mode == "lexicon":
            records = [
                r
                for r in self.construction_pool() + self.supplemental.pool()
                if not r["semantic_issues"] and r["status"] == "constructed"
            ]
        else:
            sequences = (
                DEMO
                if mode == "examples"
                else ["".join(p) for p in itertools.product(self.input_roots, repeat=2)]
            )
            records = [self.compose(s) for s in sequences]
        if self.sensory_model:
            by_reading = {(tuple(r["sequence"]), r.get("reading", "target")): r for r in records}
            for sequence in {tuple(r["sequence"]) for r in records}:
                chars = list(sequence)
                if self._sensory_interpret(chars):
                    by_reading[(sequence, "sensory_channel")] = self.compose(
                        "".join(chars), reading="sensory_channel"
                    )
            records = list(by_reading.values())
        records = [
            r
            for r in records
            if (not head_class or r["meta_class"] == head_class)
            and (not length or len(r["sequence"]) == length)
            and matches_theory(r["theory"], element_filter, yin_filter)
        ]
        before_unique = len(records)
        if unique:
            seen = set()
            filtered = []
            for r in records:
                identity = (
                    r.get("semantic_group_id") or tuple(r["sequence"]),
                    r.get("reading", "target"),
                )
                if identity not in seen:
                    filtered.append(r)
                    seen.add(identity)
            records = filtered
        return {
            "items": records[offset : offset + limit],
            "total_sequences": len(records),
            "before_unique": before_unique,
            "offset": offset,
            "limit": limit,
            "filters": {
                "element": element_filter,
                "yin_yang": yin_filter,
                "length": length,
                "unique": unique,
            },
            "note": "有构式也不等于已有单字。五行关系方向随构式依存边；筛选要求至少一条边符合指定关系。",
        }
