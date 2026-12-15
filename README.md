# MetaChinese

**一组字根能表达几种意思？** MetaChinese 用汉字标识字根，用分层结构记录每个字根在组合中承担的角色。你可以切换读法，查看规则如何得出释义，以及哪些信息仍然缺失。

**How many readings can one sequence of roots have?** MetaChinese is an experimental system for composing meanings. Chinese characters identify roots. A nested structure records how each root contributes to a reading. The offline Python engine shows the rule, the resulting interpretation and the information still needed.

[快速上手 · Quick start](#quick-start) · [组合规范 · Specification](SPEC.md) · [双语样例 · Examples](examples/readings.json) · [贡献 · Contributing](CONTRIBUTING.md)

## 耳＋視

| 读法 / Reading | 耳的角色 / Role of 耳 | 组合义 / Interpretation |
| --- | --- | --- |
| `target` | 被察看的对象 / visual target | 察看耳 / Look at an ear |
| `sensory_channel` | 注意所经的感官 / sensory channel | 主动倾听指定声音或声源 / Listen actively to a sound or source |

第二种读法保留了「把注意力投向某个目标」的关系。即使没有听见，倾听这个动作仍可成立。

The second reading keeps the act of directing attention toward a target. Someone can listen intently and still hear nothing.

## Quick start

下载并解压仓库，在项目目录里运行以下命令。只用 Python 标准库，建议 Python 3.11 或更新版本。Windows 可将 `python` 换成 `py -3`。

Download and extract the repository, then run these commands from its root. Use Python 3.11 or newer. No packages, accounts or network access are needed to run the engine. On Windows, `py -3` can replace `python`.

```sh
python metachinese.py 耳視
python metachinese.py 耳視 --reading sensory_channel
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
