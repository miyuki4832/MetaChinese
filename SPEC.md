# MetaChinese · 组合规范 / Composition specification

## 字根 / Roots

每个字形指向一个选定义项。例如 `自` 指鼻，`金` 作词汇输入时指金属材料。矩阵以日月五行分行，以词性和功能分列。格内字根的当前定义、角色和研究状态见[工作矩阵](spec/seven_by_five_matrix_review.json)。

Each character identifies one selected sense. For example, 自 refers to a nose, and the lexical input 金 refers to metal as a material. Rows group roots by the Sun, Moon and Five Phases. Columns group them by grammatical class or function. The [matrix](spec/seven_by_five_matrix_review.json) records definitions, roles and review status.

| 行 / Domain | 名 N | 乍 V | 然 Adj | 时 Tra | 则 Conn |
| --- | --- | --- | --- | --- | --- |
| 日 Sun | 旦 | 行 | 杲 | 出 | 逐 |
| 月 Moon | 夕 | 退 | 白 | 朏 | 視 |
| 火 Fire | 舌 | 焚 | 赤 | 熯 | 炙 |
| 水 Water | 耳 | 涉 | 黑 | 既 | 至 |
| 木 Wood | 目 | 折 | 直 | 死 | 束 |
| 金 Metal | 自 | 取 | 利 | 易 | 用 |
| 土 Earth | 山 | 埶 | 黃 | 入 | 才 |

行名和列名也能作为[独立输入](spec/supplemental_research_inputs.json)。七个行名各有词汇义。名、乍、然固定已有的名词、动词和形容词用法。时需要转化过程和时间范围。则需要指定连接关系。

The headings supply [12 additional inputs](spec/supplemental_research_inputs.json). The seven row labels have their own lexical senses. 名, 乍 and 然 mark an established nominal, verbal or adjectival use. 时 needs a transition process and interval. 则 needs a specified relation. For example, 日月则 leaves the relation between the Sun and Moon open.

## 层级 / Tiers

壹是基础层。贰、叁、肆每层由 2–4 个直接前一级的构件组成，保留子树。独立的归类允许跨层，长度限 2–4 字，当前生成器尚未实现归。设计要求单个外语词根对应单个 MetaChinese 字根。内部展开、自然语言释义和最终单字指派分别记录。

壹 is the base tier. Each 贰, 叁 or 肆 unit contains two to four children from the immediately preceding tier. The separate 归 category allows mixed tiers within a two-to-four-character limit and remains unimplemented. The design calls for one MetaChinese root per foreign root. Internal structure, a natural-language gloss and an assigned character are separate records.

```python
from research_generator import ResearchGenerator
from tiered_generator import base_units, combine_units

engine = ResearchGenerator()
reading = engine.compose("夕耳視既", reading="sensory_channel")
print(reading["semantic_key"])
print(reading["open_parameters"])

units = base_units(engine)
left = combine_units(*units[:2])
right = combine_units(*units[2:4])
tree = combine_units(left, right, tier="肆")
print(tree["structure"], tree["semantic_warnings"])
```

在「夕耳視既」中，夕限定停止的阶段。先前的倾听可以更早开始。叁、肆层输出保留子树和待审问题，子项间的语义联系仍需审查。

In 夕耳視既, the evening time constraint applies to the cessation of listening. Listening could have started earlier. Higher-tier proposals preserve their children and flag unresolved semantic links across subtrees.

## 输出 / Output

| `status` | 含义 / Interpretation |
| --- | --- |
| `constructed` | 有可执行构式，可保留情境参数 / A rule applies. Contextual roles may remain open. |
| `parameterized` | 构架成立，仍缺必要参数 / A required parameter is missing. |
| `conflict` | 同一范围内的约束冲突 / Constraints conflict within the same scope. |
| `unsupported` | 暂无适用构式 / No rule applies yet. |
| `higher_tier_research_proposal` | 高层结构待审 / A higher-tier structure awaits review. |

`bindings` 说明角色如何分配，`open_parameters` 列出待填信息。五行关系沿依存方向标注。日投影到火、月投影到水是本模型的计算约定。读法与单字指派分开审核。

`bindings` describes role assignments. `open_parameters` lists missing information. Five Phases annotations follow directed dependencies, using Sun → Fire and Moon → Water as modeling conventions. A proposed reading leaves the final single-character assignment open.
