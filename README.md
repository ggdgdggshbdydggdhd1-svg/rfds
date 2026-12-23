# RFDS · 符文战场有限决策研究工具

**RFDS 4.12-rc1 · Lite 0.2**　[下载新版源码与示例](rfds-4.12-rc1.zip) · [在线试算](https://ggdgdggshbdydggdhd1-svg.github.io/rfds/) · [校验值](SHA256SUMS)

对手让过了，下一步能不能放心进攻？RFDS 根据双方能看见的行动、费用和补牌推演局势。新版加入双边暗手判断、对手行为假设、换先后手模拟与逐局回放。只需 Python 3.10 及以上版本的标准库。

RFDS is an offline Python toolkit for studying decisions under hidden information. The new release includes a two-sided solver and a replayable simulation engine. The original browser demo and 3.6 source remain available below.

## Try one decision

Run the [standalone example](pass_example.py) with Python 3.10 or later. It uses exact fractions and the standard library. No network, API key or game client is needed.

```sh
python pass_example.py
python pass_example.py --forced
```

There is one removal card among ten unseen cards. Two of those cards are in the opponent’s hand. Two equally likely play styles use a legal removal spell 75% or 25% of the time. Their style stays the same across both decisions.

| Observation | Chance they hold removal | Chance they use it at this decision |
| --- | ---: | ---: |
| Before the first decision, with enough resources | 1/5 | 1/10 |
| They had enough resources and passed | 1/9 | — |
| They drew once after that voluntary pass | 2/9 | 7/72 |
| Alternative case, they lacked the resources to respond and passed | 1/5 | — |

A voluntary pass makes holding removal less likely. A forced pass tells you nothing about their hand. After the draw, holding removal and being willing to use it are still related. The example keeps those probabilities together as it updates each possible hand and play style.

## What changed

**RFDS 4.12-rc1** tracks private draws on both sides. Actions depend on what the acting player can observe. The recorded development checks cover 96 independently enumerated scenarios, 48 probability updates after a pass and 26 written decision reviews.

**RFDS Lite 0.2** swaps starting positions under the same seed, excludes incomplete pairs from win counts and replays individual games. A recorded batch completed 64 pairs, or 128 games. In a separate evaluation with learning disabled, the learned policy won 191 of 480 games and the baseline won 204 of 480. The baseline remains the default.

## Run the new solver and replay a game

Extract [rfds-4.12-rc1.zip](rfds-4.12-rc1.zip) and enter the rfds folder.

```sh
python -B pass_example.py
python -B pass_example.py --forced
python -B scripts/rfds.py check
python -B scripts/rfds.py duel references/duel412-second.json
```

### Lite 0.2

```sh
python -B lite/league.py match --deck original --vs vegas --pairs 64
```

Use the run name printed by this command to replace RUN_NAME below. The replay recalculates the game, checks the engine and deck fingerprints, and compares the result with its recorded digest.

```sh
python -B lite/league.py replay lite/out/league/RUN_NAME --row 11
```

The reference run on Python 3.10 completed 64 pairs and 1,622 turns. Row 11 ended 8–7 after 13 turns. Both games in a pair must finish for the pair to count. The decks and training examples are development fixtures. The learned policy remains experimental.

## 版本与范围

4.12-rc1 支持双方暗手、补牌和对手行为假设。Lite 0.2 用相同种子交换先后手，支持配对模拟、回放和本地策略实验。公开版共用一份引擎，使用精简测试参数，仅覆盖随包对局样例和九套开发牌表。禁限检查也只覆盖这些测试输入。完整卡表、原始规则文本、私有对局和模型记录均未打包。其他研究模块可能需要另行准备兼容的本地输入。

运行产生的结果只写入 `lite/out`。发布文件带有校验值，修改源文件后请重新生成校验清单。策略结果尚未经独立实战校准。P10 独立验证仍未完成。

## Original 3.6 demo and source

[在线试算 · Interactive demo](https://ggdgdggshbdydggdhd1-svg.github.io/rfds/) · 修改四个收益，比较两条路线的最坏结果，下载 P08 输入。仅演示单世界、两层、单目标 maximin。已用 625 组输入对照 Python 求解器。示例收益由用户设定，无法自动推导完整对局。

An experimental Python toolkit for bounded Riftbound decisions. It evaluates a supplied action tree and returns a replayable certificate. This is an independent fan project.

**3.6 experimental** · Python 3.10+ · 标准库 · 离线

## Run the solver directly

Clone this repository and run these commands at its root. The demo needs only Python 3.10+. The cross-check also needs Node.js. No archive extraction, external card data or API key is required.

```sh
python -B demo.py
python -B test_lab.py
```

The example chooses **hold**, with a guaranteed score of 1. The test compares the browser and Python solver on all 625 combinations of four payoffs drawn from −2, 0, 1, 2 and 3. It checks ties and guaranteed scores. Both implementations share the same input tree. This measures agreement on a small example, not game strength.

Read [the solver](decide.py), [scoring](scoring.py), [resource scheduling](rfds_resource.py) and [input specification](ABI.md). The root copy uses local imports. The archived snapshot retains its original module layout.

### Proposed next steps

Add examples with indistinguishable observations, document rejected inputs and publish small counterexamples when implementations disagree. Please report discrepancies with a minimal input and the expected choice.

### License scope / 授权范围

The [MIT License](LICENSE) covers the maintainer's original RFDS software, including the Python modules, supporting capability definitions, web demo and tests, and the maintainer's original code inside the source snapshot. Third-party material, card data, game rules, trademarks and reference materials are excluded. No rights in the underlying game are granted.

仅对维护者自有的 RFDS 原创代码及配套程序定义采用 MIT 许可。压缩包内的原创代码同样适用。第三方内容、卡牌数据、游戏规则、商标、参考资料不在授权范围内。

## 3.6 实验源码包

下载并解压 `rfds-source.zip`，进入含有 demo.py 的文件夹。使用以下命令。

```sh
python -B demo.py
python -B demo.py --full
python -B scripts/rfds.py check
python -B scripts/rfds.py draw 39 8 5
```

### 例题：进攻还是留守？

假定我方有两个行动，对方能回应或放过。下面是教学用的效用值，可在 demo.py 里修改。

| 我方选择 | 对方放过 | 对方回应 | 最差结果 |
| --- | ---: | ---: | ---: |
| push · 进攻 | 3 | 0 | 0 |
| hold · 留守 | 1 | 1 | 1 |

最大化保底收益时选择 **hold**。把进攻被回应的收益改成 2，最优选择就会变成 push。演示脚本中的断言也需要相应修改。加入 `--full` 可查看决策证书，逐条复核对手回应与保底值。

## 读代码

- `scripts/runs/P08/decide.py` 从有限树中搜索策略。输入与边界见同目录 ABI.md。
- `scripts/runs/P05/scoring.py` 处理两处战场的得分记录，`P06/resource.py` 处理行动资源。
- `scripts/runs/P07/belief.py` 处理隐藏信息。不同可能局面在玩家观察相同时必须沿用同一决策。
- `scripts/runs/P09/consistency.py` 用组合计数分析起手。`scripts/evaluation/pressure01` 保存局部压力测试。
- `scripts/sim36` 和 `references` 提供实验模块、样例与原设计笔记。

## 适用范围与数据

这份源码包保留决策核心、测试和示例，移除了完整卡表、规则书原文、原始输入资料及个人运行记录。无卡表时 check 只执行基础检查，并明确列出跳过部分。card、arena、sim、study 等依赖完整卡表的命令需要自行准备兼容的 references/inputs/cards.json。其他资料按原文档中的相对路径补齐。

研究使用历史快照。只评估提供的动作和回应，无法保证菜单完整或当前规则适用。P10 评估仍为 **BLOCKED**。没有实战胜率或模型提升结论。
