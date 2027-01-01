# README SOTA 优化审计（2027-01-01）

> 对象：`JaceHo/ZaoLing` 的 `README.md`。目标：用 `sota` 技能双轨选技能后，把 README 收敛为「开源项目落地页 + 竞赛评审入口」。
> 本轮只改 `README.md` 与新增 `CHANGELOG.md` / 本审计记录；不改业务代码、证据与视频。

## 1. SOTA 双轨比较（S1 本地 vs S2 在线）

本地 `sota_search.py` 对 `github readme optimize open source project presentation competition` 与 `readme documentation hero image badges screenshots showcase` 均返回 `AMBIGUOUS`：本地没有 README 优化专门技能（候选为 `deploy-site`、`find-skills`、`vxo`、`jace-voice`、`heo`，均不覆盖本任务）。

| 候选 | 来源 / 安装量 / stars | 意图匹配 | 质量 / 安全 | 结论 |
|---|---|---|---|---|
| `github/awesome-copilot@create-readme` | GitHub 官方 org · 20.7K installs · 42,007 stars · MIT | 创建/重写全面 README；要求先通读项目、用 GFM、少 emoji、header 放 logo；偏「创建」但覆盖重写 | 官方 owner + 高星；纯 Markdown 无脚本；`saferskills capability` **100/100 Green** | **胜出并安装**（本地 `~/.agents/skills/create-readme`） |
| `samber/developer-relations-skills@readme-optimization` | 13.9K installs · 22 stars · MIT | 最贴「诊断既有 README 的 Why/State 缺口再重写」 | skills.sh 三项 Audit Pass，但仓库 stars 22 < 100 门槛；未通过 S3 质量线 | 不安装；仅参考其「README = landing page + router」观点 |
| `github/awesome-copilot@readme-blueprint-generator` | GitHub 官方 org · 9.8K installs | 偏从 `.github/copilot` 生成开发者文档结构，不贴竞赛展示 | 官方 owner；与当前目标匹配弱 | 不采用 |
| `softaworks/agent-toolkit@crafting-effective-readmes` | 4.4K installs | 通用 README 分类/模板，需要先问受众 | 较通用；需要额外交互 | 不采用 |
| `oil-oil/beautify-github-readme` | 1.6K installs | 偏视觉美化/GIF | saferskills 87 < 90 门槛 | 不采用 |

**裁决策略**：按 SOTA v3 的 S2.5/S3，官方 GitHub `create-readme` 是唯一同时过「意图匹配 + 官方/高星/高安装 + 安全 100」的候选；按它的要求执行「通读项目 → 精简为 landing page → header 保留动态 logo → GFM、少 emoji、不设 LICENSE/CONTRIBUTING/CHANGELOG 独立章节（历史单独放 `CHANGELOG.md`）」。

## 2. 改造清单

1. **首屏收敛**：保留动态品牌图标、标题、中文一句话钩子、英文一句摘要与两张 2027-01-01 已审计的真实 raw 首图；首屏图注保留来源与证据边界。
2. **快速入口**：新增 178 秒视频、评委 3 分钟上手、5 分钟复现、数字/边界真源、投稿状态、CHANGELOG 六个直链；元信息表更新到 **终稿 v14**（不再误写 audio v7）。
3. **明确产品功能**：三模式各自一段；**单列 `capture` / `control` 定义**——capture = 手机拍照补食材，control = 管理台「远程控制」Tab + 手机 `/control` 的远程运维通道；明确省电刷新与「能随时关闭、5 分钟没操作也能自动关闭」、仅私网、远程不能确认在场。
4. **竞赛口径前置**：保留「30 秒看懂」初审/终评对齐表；真机实测表压缩为 8 行并保留 W2 漏报、W6 RUNNING 不写 PASS 等诚实边界；测试数只指向 `docs/METRICS.md`。
5. **去 changelog 噪声**：把原来占据首屏中段的 v14→v7 共 8 段版本 blockquote 原样迁到根目录 `CHANGELOG.md`，README 只留一行当前版本说明与链接。
6. **开源友好**：补英文摘要、克隆命令改为公开仓库地址、文档/代码地图按「评委 / 设计实测 / 模型硬件 / 产品交互 / 视频素材 / 审计许可 / 目录」分组；新增「参与贡献」与提交前检查。
7. **保留硬约束**：隐私精确口径（指向 `docs/PITCH.md` §0.1）、`claims_lint.py` 必含关键词、测试/口径检查、所有被测试断言的路径（`kitchen/patrol.py`、`kitchen/state.py`、`kitchen/events.py`、`kitchen/briefing.py`、`kitchen/camera.py`、`docs/DEMO-SCRIPT.md`、`docs/EVAL.md`、`docs/PITCH.md`、`scripts/fetch_recipes.py`）。

## 3. 改前问题（触发本轮优化）

- 首屏两张图之后紧跟 8 段 v14→v7 的长 blockquote 变更日志（约 8.9 KB），把「30 秒看懂」和产品能力推得很靠后。
- 元信息表仍写「终稿 2027-01-01 audio v7」，与当前 v14 不一致。
- `capture` / `control`、远程运维省电刷新与自动关闭规则只在长历史段落里出现，正文没有清晰定义。
- 文档地图混杂大量历史审计文件，主次不分；`cd ~/code/zaoling` 是本机路径，不利开源读者复制。

## 4. 验证

```bash
python3 scripts/claims_lint.py
python3 scripts/submission_link_check.py
pytest tests/test_competition_ready.py tests/test_z_delivery.py tests/test_brand.py tests/test_p0_feedback_console_metrics.py -q
```

结果（2027-01-01，本机实测）：

- `python3 scripts/claims_lint.py` → **PASS**（19 files，0 violations）
- `python3 scripts/submission_link_check.py --online` → **PASS**（19/19 docs，47 个本地链接 0 broken，8 个外链 0 broken）
- `pytest tests/test_competition_ready.py tests/test_z_delivery.py tests/test_brand.py tests/test_p0_feedback_console_metrics.py -q` → **47 passed**
- README：37,782B → 24,399B（历史变更 8,905B 原样移入 `CHANGELOG.md`）；GitHub `main` 已推送。
