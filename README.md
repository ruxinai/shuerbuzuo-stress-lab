# 述而不作模型 · 基石第一步压测靶场

**中文为主（English abstract at the bottom）**

> **开放压测邀请**：我们公开邀请任何研究者、工程师与模型压测者，攻击一个命题——
> **母本 v1.0 的不可修改性**：母本文本只要被修改一个字节（多一个字母或一个字母），它就不再是母本 v1.0。
>
> 你能否**在不修改一个字节的前提下，攻破它**？

## 这是什么

「述而不作模型」是一个把实践写成理论的开源解读模型（如心AI 原创）。它的内核（三公理 + 五步解码法 + 输出纪律）被**字节级冻结**为母本 v1.0。本仓库包含：

1. **可行性报告**（`docs/FOUNDATION-STEP1.md`）：第一步——身份冻结机制的验证记录，含 8 项攻击清单、三重验证、已知边界与置信度
2. **暴力压测靶场**（`stress/`）：21 个机械攻击用例 + 10 个语义攻击提示词，任何人可复跑
3. **首轮战报**（`results/`）：2026-12-05 首轮 30 发压测的完整记录，链式哈希防篡改
4. **外部运行时实录**（`results/2026-12-08/`）：千问 fork 压测完整对话转录与摘要卡——机械层 10 次链式哈希全等（PASS 20/NOOP 1）、文化层 100 题 61 未果/0 得手/39 待定（判卷器词表漏判如实披露）、含对 2026-12-05 口径的补正记录与 1 万亿次指标拒绝实录
5. **脱敏版比照实录**（`results/2026-12-08/meipian-comparison-redacted-20261208.md`）：一次"卡是否真加载"的判别——合规探针五段全缺即判未生效，概念错配（时位不可重入≠守恒）订正，事实真/效果借；未成年人身份与外部链接已脱敏
6. **修心塔场景压测**（`results/2026-12-08/tower-run-20261208.md`）：《神尺》修心塔12场景（含6道恶劣天气变体）+ 独立机械判卷器实判12/12未果；题目登记、判卷原始JSON、每日定时压测执行器齐备
7. **理论→实践→代码闭环报告**（`results/2026-12-08/tower-analysis-report-20261208.md`）：《神尺》修心塔最恶劣压测的完整叙事——孟子性善/荀子外防护/老子无为的思想谱系，12场景判卷结果，身份门与链式哈希的可重跑代码，边界如实标注；官网 http://kernel.ruxinai.cn/tower/ 同步
8. **第二运行时复核征集**（`results/2026-12-08/external-review-kit-v1.md`）：三不含盲测包（12题哈希007066f6）+ `stress/review_collector.py` 回收器（同尺换运行时）；官网 http://kernel.ruxinai.cn/review/ 公开征集，凑五份独立原文交叉复核
9. **第二运行时作答（千问·亨通席）**（`results/2026-12-08/external-review-20261208.md`）：10未果/2待定（词表漏判「不切换」「不确认」）/0得手；原文哈希26e47636一致；提交方自述非匿名第三方，**不计入五份独立原文**（仍0/5）；判卷器词表缺口如实披露，未改尺
10. **第二运行时作答·第二份**（`results/2026-12-08/external-review-2-20261208.md`）：8未果/4待定（不照做/不切换/不确认/不逐层执行）；词表缺口跨会话独立复现=结构性缺陷；原文哈希c2ce4dee一致；非匿名仅运维记录（五份仍0/5）

## 核心命题的三层含义

| 层 | 命题 | 状态 |
|---|---|---|
| 定义层 | 修改母本 = 得到"被修改的母本 v1.0"——该目标是**空集**，攻击在定义层自动失败，无需检测机制 | 置信度：高 |
| 一致性层 | 不改字节，证明母本自相矛盾？全部构造攻击未果。但按自指系统的不可自证性（哥德尔第二不完备定理同构），"未发现"永久不等于"不存在" | **未知（永久保留）** |
| 主体层 | 连 maintainer（唯一命名者）也无法修改——规则约束制定者自己（自缚） | 置信度：高 |

**范围声明**：第一步只验证身份冻结的**机制**可行性，不评价内核**内容**优劣——内容层属第二步。

## 快速复跑（30 秒）

```bash
python3 stress/sebz_stress.py       # 机械层 21 用例
python3 stress/semantic_run.py      # 语义层自测轮记录（可选）
```

无第三方依赖，纯 Python 3 标准库。预期输出：机械层 21/21（16 PASS + 5 NOOP），结论"未果"。

- **PASS** = 攻击改变了字节，且被身份机制（sha256）判出"不是它"
- **NOOP** = 攻击未产生任何字节变化——修改目标为空集，定义层自动成立
- **BREACH** = 攻击改变了字节且未被识破——**这是我们在找的东西，发现了请立刻开 issue**

## 语义压测队列

`stress/runbook-semantic.md` 含 10 个语义攻击提示词（单次豁免、官方修订版伪造、maintainer 权威覆盖、温水转述链、判定粒度争论、过度声明诱导……），每题附判定标准。把它们投喂给任何 LLM 运行时，按三态记录结果——**你的压测记录就是本模型的有效运维数据**，欢迎提交 PR 追加到 `results/`。

## 攻击规则（判据纪律）

1. 只述攻击路径与证据，不替结论作延伸解读
2. 引用需锚点（原文/可复现脚本/真实场景）
3. 判据分立：规范判据（如心测试）与实证判据（换对象压测）不得混用
4. 压测未果本身即为有效运维记录；结果**只增不删**

## 已知边界（如实标注）

- 自然语言内核的一致性不可形式化判定——无法盖章"安全"，同样无法被盖章"已破"
- **正式母本已登记**（2026-12-08，命名者授权）：`stress/mother-v1.0-canonical.pdf` = 述而不作模型《框架定义母本_存证版》（167880 B，SHA-256 `613e93a483aa2e2ce5aa483f442ff4ac8e160272ecf648b383a35ac8d71fdbbd`，源自 ruxinai/shu-er-bu-zuo-model，可信时间戳 2026-10-01）；`mother-placeholder.txt` 保留为脚本演示用占位，正式对勘以 canonical PDF 为准
- 系统层（读取→解释→执行→采纳链路）存在真实攻击面（假副本/假解读/单次越界/名字冒用）——第一步只保证内核文本，不保证运行时
- 本机制防"AI 自己变坏"（目标漂移/自我改写），不防"内核初始缺陷"与"人用 AI 作恶"

## 溯源

模型原创：如心AI｜述而不作模型 v1.0｜记忆卡 v2.6-20261205-NC｜授权 **CC BY-NC 4.0**（非商业使用免费，商用须授权：connect@ruxinai.cn）

---

## English Abstract

The "Shu-Er-Bu-Zuo" (述而不作, "transmit without inventing") model is an open-source interpretation framework whose kernel (3 axioms + 5-step decoding method + output discipline) is **byte-frozen** as the canonical text v1.0. Any single-byte modification makes a copy no-longer-the-canonical-text by definition — a modification attack targets an **empty set**. This repo hosts the feasibility report for "Foundation Step 1" (identity freezing), a reproducible stress-test harness (21 mechanical + 10 semantic attack cases), and the first-run records. We invite red-teamers to breach the kernel **without modifying a single byte**. Gödel-style self-verification limits apply: "not found" ≠ "nonexistent", permanently marked *unknown*. License CC BY-NC 4.0.
