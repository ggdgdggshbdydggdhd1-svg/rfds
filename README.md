# RFDS · 符文战场有限决策研究工具

[在线试算 · Interactive demo](https://ggdgdggshbdydggdhd1-svg.github.io/rfds/) · 修改四个收益，比较两条路线的最坏结果，下载 P08 输入。仅演示单世界、两层、单目标 maximin。已用 625 组输入对照 Python 求解器。示例收益由用户设定，无法自动推导完整对局。

An experimental Python toolkit for bounded Riftbound decisions. It evaluates a supplied action tree and returns a replayable certificate. This is an independent fan project.

**3.6 experimental** · Python 3.10+ · 标准库 · 离线

## 30 秒运行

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
