# 烹饪模式：开始即念第 1 步 + 上一步（2026-12-29）

用户反馈两件事：① 点「开始教学」后第一句像静默没念；② 做菜步骤只有「下一步」，想重听/退一步没有按钮。

## 现状与根因

- 旧 UI 流程：`CookSession.start()` 先 emit 一段含「省 15～25 元」的开场白，`cook_next()` 紧接着 `next()` 再 emit 第 1 步；真板 640×480 上这是两条排队语音，且第一条很长，用户感知成「没念第 1 步」。
- 板端 TTS 实际还叠加了外部故障：MAP `/audio/speech` 返回 `402 insufficient_quota`（账户余额不足），`VoiceSink` 降级为本地提示音。该问题需要充值或换可用 TTS 服务，不是 UI 代码能修复的。
- 旧做菜页底部只有 `下一步 / 重做 / 换一道`；`CookSession.undo()` 与语音「上一步」早已存在，但触屏没有入口。

## SOTA 做法（检索结论）

- CHI 2024《Cooking With Agents》：上下文感知语音助手必须跟踪菜谱进度，用户习惯 next / previous 逐步导航与编号步骤；否则容易上下文错位。https://dl.acm.org/doi/10.1145/3613904.3642183
- CookEase 语音命令：朗读当前步骤并支持 Next / Previous / Repeat。https://cookeaseapp.com/help/article/voice-commands-and-hands-free
- Amazon Condita 任务 bot 状态机：多模态任务按明确状态推进，支持回退纠正。https://cdn.amazon.science/a3/01/4fd8b35440a28dc67141024003da/condita-a-state-machine-like-architecture-for-multi-modal-task-bots.pdf
- HCI cooking assistant 评测与通用 VUI 原则：提示简短、先给当前可执行动作、减少前导认知负担；回退/撤销入口要显式可见。https://iihm.imag.fr/coutrix/ens/M2-AI-MoSIG-HCI/20252026/Group15.pdf
- Audio Chef 同类产品：当前步骤朗读 + 导航控制。https://theaudiochef.com/
- Stanford SUI heuristics / NN-g 回退原则（辅助）：https://hci.stanford.edu/publications/2018/speech-he/sui-heuristics.html ；https://www.nngroup.com/articles/phone-tree-guidelines/

## 修改

- `kitchen/cooking.py`
  - `start(now=None, *, announce=True)`：默认兼容旧行为，可 `announce=False` 只重置状态。
  - 新增 `start_first(now=None)`：重置后用一条语音把「来做{菜}，{份量}人份，一共{N}步。」与第 1 步（+计时承诺）合并播报。
  - `next(now=None, *, lead_voice="")`：支持把前导和当前步骤拼成同一条语音。
- `kitchen/board_ui.py`
  - 新建/reset 做菜会话时改走 `start_first()`；重开也直接念第 1 步。
  - 新增 `cook_prev()`：调 `undo()` 回退并重播上一步，同步步骤/进度/状态；成功回退提示「已回到第 N 步 · 再听一遍」。
  - 做菜页底部 4 按钮同排：`下一步`(200) / `上一步`(132) / `重做`(116) / `换一道`(136)，gap 8，高 74；`下一步`仍在最左 x=16，保持与「确认看推荐/开始教学」同一主操作位。
  - tap 分支支持 `recipe_prev`：写 `ui_events.jsonl` 的 `recipe_prev`、审计 `cook/prev`、触发 `step_change(trigger=button_prev)`。
- `kitchen/hw_test.py`：管理台远程按钮表补 `recipe_prev`（上一步）。
- 测试：`tests/test_cooking.py::test_start_first_speaks_first_step_in_one_utterance`；`tests/test_board_ui.py::test_cook_prev_button_goes_back_and_repeats_step`；更新做菜按钮集合断言。

## 验收

- 相关测试：`tests/test_board_ui.py tests/test_cooking.py tests/test_cro_social_v8.py tests/test_social_sota_power_hardware_angles.py tests/test_cro_sota_interaction_round4.py tests/test_hw_test_bridge.py` → 89 passed, 6 skipped。
- 全量测试与真板部署记录另见当轮提交说明。真板听到「真实人声第 1 步」仍需 MAP 账户恢复或改用可用 TTS；当前降级为提示音时，代码链路已验证只 emit 一条合并语音。
