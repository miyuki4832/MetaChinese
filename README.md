# MetaChinese

**能不能像写数学表达式一样，用有限的字根构造复杂的词义？**

**Can we build complex meanings from a finite set of roots, the way we build mathematical expressions?**

MetaChinese 是一项关于词义构造的语言实验。它用汉字标识字根，给每个字根选定一个义项，再用明确的规则把这些意义组合起来。项目想检验的是，当我们把一个词拆开再重建时，能否说清它表达了什么，又有哪些意思是读者自己补上的。

MetaChinese is an experiment in how words carry meaning. Each root has a Chinese character as its label and one selected sense. Explicit rules combine those senses. By taking a word apart and building it back up, we can ask which parts of its meaning the rules capture and which parts a reader supplies.

[快速上手 · Quick start](#quick-start) · [组合规范 · Specification](SPEC.md) · [双语样例 · Examples](examples/readings.json) · [贡献 · Contributing](CONTRIBUTING.md)

**[这 35 个字是怎么选出来的？](https://miyuki4832.github.io/MetaChinese/)**　[文字版](docs/README.md)　从「水 → 空位 → 泉 → 耳」看一次取舍，逐字核对早期用例、被撤回的候选与反例。26 份快照记录了每格的变动。

**[How were the 35 characters selected?](https://miyuki4832.github.io/MetaChinese/)** · [Text version](docs/README.md)　Follow the Water noun slot from 水 through a vacancy and 泉 to 耳. Compare 26 snapshots, references, rejected alternatives and open questions. The detailed notes are in Chinese.

## 从「听了，却没听见」开始 / Listening without hearing

你把耳朵贴在门上，听了半分钟，却什么也没听见。这句话为什么成立？「倾听」描述你把注意力投向声音，「听见」则说明你确实感知到了声音。要构造「倾听」的词义，规则得允许门后一直安静。

You press your ear to a door and listen for thirty seconds. You hear nothing. The sentence makes sense because *listening* describes where you direct your attention, while *hearing* means you actually perceive a sound. A rule for *listen* must allow for silence.

在 MetaChinese 里，`耳` 指器官，`視` 表示把视觉注意力投向目标。把它们写成 `耳視`，有两种读法。区别在于耳朵在这个动作里扮演什么角色。

In MetaChinese, `耳` denotes the organ and `視` directs visual attention toward a target. The same sequence, `耳視`, supports two readings depending on the role of the ear.

| 读法 / Reading | 耳的角色 / Role of 耳 | 组合义 / Interpretation |
| --- | --- | --- |
| `target` | 被察看的对象 / Target | 察看耳朵 / Look at an ear |
| `sensory_channel` | 感知所用的器官 / Sensory channel | 主动倾听指定声音或声源 / Listen for a particular sound or to a source |

第二种读法用听觉替换视觉，保留「主动将注意力投向目标」这层关系。[这条规则](spec/sensory_channel_construction.json)只在指定构式里生效。你可以试着把 `耳` 换成 `舌`，看看为什么目前的规则还推不出一般意义上的「感受」。

The second reading switches the channel from sight to hearing while preserving directed attention. [This rule](spec/sensory_channel_construction.json) applies only to a registered construction. Try replacing 耳 with 舌 (tongue). What further rule would justify a leap from one particular sense to *feeling* in general?

## 一个字根的内部 / Inside a root

「立体字根」的设计让一个字根可以同时有两种表示。对外，一个确定的字根用单字标识。向内展开，可以看到组成它的字根、各自的角色，以及每条规则作用的范围。研究中的构式可以先有内部结构，等词义核定后再决定用哪个字表示。

A root can have two representations. A single character identifies it from the outside. Open it up and you can trace its components, their roles and the scope of each rule. Researchers can test a proposed structure before assigning it a character.

以 `夕耳視既` 的感官通道读法为例。**傍晚停止的是倾听，门后的声音可能还在继续。**

Consider the sensory reading of `夕耳視既`. **The listener stops listening in the evening. The sound behind the door may continue.**

```text
夕   傍晚 / in the evening
└── 既   停止 / stop
    └── 耳視   主动倾听 / listen
        ├── 耳   听觉通道 / auditory channel
        └── 視   指向目标的注意 / directed attention
```

从内向外读，`既` 作用于倾听这个过程，`夕` 限定停止的时间。倾听可以在午后就开始。图中画的是意义的作用范围，四个输入仍直接构成一个贰层候选。

Read from the inside out. 既 ends the act of listening. 夕 places that ending in the evening. Listening could have begun in the afternoon. The diagram shows semantic scope. All four inputs are direct children of one tier-two candidate.

## 从哪里选字根 / Choosing the roots

壹字根要尽量单义、独立，还要能反复参与构词。项目借用日、月与五行作一条轴，以词性和功能作另一条轴，形成 [7 × 5 的研究矩阵](SPEC.md)。例如水行名格选 `耳`，月行则格选 `視`。矩阵给出候选位置，每个字的选定义项、早期用例和独立性都需要另行核查。

The search starts with roots that have one clearly defined sense, can stand independently and can contribute to many constructions. A [7 × 5 matrix](SPEC.md) places the Sun, Moon and Five Phases on one axis and grammatical classes and functions on the other. For example, 耳 occupies the Water row and noun column. 視 occupies the Moon row and relation column. Each candidate still needs evidence for its selected sense, early use and independence.

| 层级 / Tier | 构造方式 / Construction |
| --- | --- |
| 壹 | 基础字根，当前按选定义项试验 / Base roots under review |
| 贰 | 2–4 个壹字根 / Two to four tier-one roots |
| 叁 | 2–4 个贰字根，保留各自的内部结构 / Two to four tier-two roots with their subtrees intact |
| 肆 | 2–4 个叁字根，继续保留下层结构 / Two to four tier-three roots with their subtrees intact |

另设的「归」允许跨层组合，长度限 2–4 字。公开引擎已能提出叁、肆层结构，子项之间的语义关系仍待审查。「归」尚未实现。

A separate category, 归, allows two to four characters drawn from different tiers. The engine proposes tier-three and tier-four structures and flags unresolved links between their parts. It does not yet implement 归.

## 跨语言的检验 / Testing across languages

长远目标是让一个外语词根对应一个 MetaChinese 字根，并能展开检查对应的理由。以英语 *listen* 和 *hear* 的听觉义为例，怎样表示「无意中听见了」，同时避免引入「主动倾听」？如果必须增加一个新字根，它贡献了哪一层原有构式无法表达的意义？

The long-term aim is to map each root in another language to one MetaChinese root whose internal structure explains the match. Take the auditory senses of *listen* and *hear*. How could the system express hearing something by accident without adding an intention to listen? If that takes a new root, what meaning does it contribute that the existing rules cannot express?

欢迎把这样的[反例和构造提案](CONTRIBUTING.md)带来讨论。尤其有用的是一对只差一个条件、却应当得到不同解释的例句。

[Counterexamples and proposals](CONTRIBUTING.md) are welcome. A particularly useful contribution is a pair of sentences that differ in just one condition and call for different readings.

## Quick start

下载并解压仓库，在项目目录里运行以下命令。只用 Python 标准库，建议 Python 3.11 或更新版本。Windows 可将 `python` 换成 `py -3`。

Download and extract the repository, then run these commands from its root. Use Python 3.11 or newer. No packages, accounts or network access are needed to run the engine. On Windows, `py -3` can replace `python`.

```sh
python metachinese.py 耳視
python metachinese.py 耳視 --reading sensory_channel
python metachinese.py 夕耳視既 --reading sensory_channel --json
python metachinese.py 旦炙熯 --json
python metachinese.py --roots
python metachinese.py --examples
python -m unittest -v
```

字形是标识符，请保留 `視` 的写法。程序的释义与角色说明主要使用中文。[样例文件](examples/readings.json)附有英文解释。

Character forms are exact identifiers. Copy `視` as written. The engine returns Chinese descriptions with machine-readable fields. The [examples](examples/readings.json) include English glosses.

## 研究范围 / Scope

首个公开版本包含 35 格研究矩阵、12 个补充输入、贰层组合引擎、叁层与肆层结构生成、五行阴阳关系标注和离线测试。原始设计由 [miyuki4832](https://github.com/miyuki4832) 提出。选义、构式细化、实现和验证工作使用了 AI 辅助。

The first public release includes a 35-cell research matrix, 12 additional inputs, a second-tier composition engine, third- and fourth-tier structural proposals, Five Phases and yin–yang annotations, and offline tests. [miyuki4832](https://github.com/miyuki4832) designed the system. AI assisted with sense selection, rule development, implementation and testing.

构式能运行，只说明规则给出了一个读法。字根的最小性、历史年代和跨语言等义关系仍需分别验证。这个版本专注于离线组合，未附带外部词典和联网工作台。

A successful construction gives a reading under the current rules. The minimality of roots, their historical dating and cross-language equivalence remain open research questions. This edition focuses on offline composition and excludes external dictionaries and the online workbench.

## 授权 / Licensing

- 代码与测试 / Code and tests — [MIT](LICENSE)
- 原创文档、规范和示例数据 / Original documentation, specifications and example data (`*.md`, `spec/`, `examples/`) — [CC BY 4.0](LICENSE-CC-BY-4.0.txt)

署名示例 / Suggested credit — [MetaChinese by miyuki4832 and contributors](https://github.com/miyuki4832/MetaChinese), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 改编时请标明修改。Indicate any changes when adapting this material.
