# README 图片审计与修复（2026-12-31）

> 背景：GitHub 公开首页 `JaceHo/ZaoLing` 的 README 首屏仍显示 2026-12-23 的旧界面图，和当前三模式板端 UI（顶栏「语音 / 巡检 / 烹饪 / 记录」）不一致，且左图预览是杂乱线缆、右图预览空态。
> 审计范围：`README.md` 全部本地链接/图片引用 + `assets/demo/` 与 `data/` 候选截图。
> 结果：所有引用路径均存在；首屏两张旧图已替换为当前 UI 的真实资产，并补充可点击整图、alt 文本与诚实来源说明。
> **2027-01-01 二次修订**：用户指出首屏左图是警告态且为正面截屏、右图是布局渲染参考（非真实场景），要求左图改用侧面实拍、右图改用真实场景，并尽量从原始素材取更好的图。已改为两张从原始手机录像抽帧的 4:3 真实现场实拍图：左 `assets/demo/board_side_safe_raw_20270101.jpg`（侧面实拍，巡检安全态「安全·今天家里一切正常」+ 三项 [OK]，无警告），右 `assets/demo/board_cook_walnut_raw_20270101.jpg`（灶台私厨真实场景：已确认 17 种食材 → 推荐 4 道，琥珀核桃仁 食材齐·可直接做）。两图均无生成内容，溯源见 §2 与 `data/readme_hero_raw_20270101.json`。

## 1. 问题截图审计

| 旧引用 | 规格 / 时间 | 问题 | 处置 |
|---|---|---|---|
| `assets/demo/board_patrol_ui.png` | 640×480 / 2026-12-23 / 199,228B | 旧版巡检页：底栏「立即巡检 / 切到离家 / 我在这里」已过时；左侧实时画面为昏暗线缆，文案「待判定」；与当前「自动巡检 / 手动巡检 / 切到离开厨房」布局不一致 | 从 README 首屏移除；文件保留作历史素材 |
| `data/board_nutrition_ui.png` | 640×480 / 2026-12-22 / 55,854B | 旧版「菜谱」标签（现为「烹饪」）；相机区空态占位；仅用于营养条回归证据，不适合作为产品首图 | 从 README 首屏移除；继续作为营养 UI 证据引用（`docs/EVAL.md` / `docs/NUTRITION-MEMORY.md`） |
| `data/board_nutrition_ui_live_20270101.png` | 640×480 / 2027-01-01 / 156,509B | 当前 `KitchenUI` 离屏渲染的烹饪页：实时台面格为 W2 真板相机帧 `video/w2_frames/w2_feiteng_zhengqi_06.jpg`，营养条为预置 1 顿示例数据；顶栏为当前「烹饪/记录」；标签「板端 UI 渲染 · 营养示例数据」 | 仅用于视频 s08a–c，不冒充真板截图、不做 README 首图；溯源 `data/board_nutrition_ui_live_20270101.json` |

## 2. 候选资产对比

| 候选 | 规格 / 大小 | 真实性口径 | 结论 |
|---|---|---|---|
| `assets/demo/board_side_safe_raw_20270101.jpg` | 1088×816 / 108,553B / SHA-256 `3079bf926078614b56b66c390e0e6c9a630d84dd7083a9ad2257fd70eb9de0e8` | 2026-12-30 原始手机录像 `Weixin Videos2026-12-30_223344_636.mp4` 27.0s 抽帧（源帧 544×960）4:3 裁切 `(0,210,544,618)` → 544×408 → Lanczos 2× 至 1088×816 + 轻度锐化；真板侧面实拍，巡检安全态「安全·今天家里一切正常」+ 灶台/水槽/人在场三项 [OK]，无警告、无人物/手部；相机画面为真实现场铁锅燃气灶 | **选为首屏左图（当前）**：侧面实物板 + 真实灶台，替代 12-28 正面警告截屏 |
| `assets/demo/board_cook_walnut_raw_20270101.jpg` | 1088×816 / 111,005B / SHA-256 `d29aea23faca9ac8822bfed30063359fa4a86e30181eac86f8a11a99eaf90903` | 2026-12-29 原始手机录像 `Weixin Videos2026-12-29_234535_195.mp4` 17.0s 抽帧（源帧 544×960）同一 4:3 裁切与 Lanczos 2× 放大；真板灶台私厨真实场景：已确认 17 种食材 → 推荐 4 道，琥珀核桃仁「食材齐·可直接做」，无人物/手部 | **选为首屏右图（当前）**：原始录像里的真实烹饪推荐场景，替代布局渲染参考图 |
| `assets/demo/live_board_screen_20261228.jpg` | 640×480 / 75,766B | 2026-12-28 live 采集的**真板当前屏幕**（`/api/hw-test/screen.jpg`），巡检「警告：锅具干烧（中）」，当前四标签顶栏与底部按钮完整可读 | 2027-01-01 按用户要求从首屏移除（首屏不展示警告态、不用正面截屏）；文件保留作巡检告警证据 |
| `assets/demo/board_recipe_dish_ref_20261228.png` | 640×480 / 134,848B | 由 `kitchen/board_ui.py` 真实 640×480 布局代码渲染的**参考图**；相机画面取自用户提供的真实灶台参考帧，**不是真板新采集的帧**（见 `docs/UI-CAMERA-REF-2026-12-28.md`） | 2027-01-01 从首屏移除（用户要求真实场景）；保留为板端 UI 布局参考 |
| `assets/demo/board_cook_step_dish_ref_20261228.png` | 640×480 / 174,542B | 同上，做菜步骤页「第 6/7 步」，锅中有菜参考帧 | 备选；适合文档内页，不作首屏 |
| `assets/demo/board_patrol_safe_20261229.jpg` | 1920×1080 / 65,693B | 真板实拍手机翻拍（有倾角与黑色边框） | 真机证据素材；为紧凑 16:9 裁切、缺实物板侧面语境，未选首屏 |
| `assets/demo/board_voice_memory_20261229.jpg` | 1920×1080 / 124,006B | 真板语音模式实拍（小灵唤醒问答 + 最近话题） | 语音证据素材；有倾角，未选首屏 |
| `assets/demo/live_admin_home_20261228.jpg` 等 live 管理台 | 1070×1070 左右 | 2026-12-28 live 管理台真实页面，画面完整、有「哈希链 OK · 1558 条记录」 | 已作为文档/成片证据；未改首屏布局 |
| `assets/demo/console_home.png` | 1280×551 / 2026-12-23 | 旧版管理台空态（0 条记录、0 轮巡检） | 不作展示主图 |

## 3. README 修复内容

- 首屏两张图均已替换为当前 UI、真实现场实拍、4:3 同规格 1088×816 资产，并改为 `<a>` 包裹，点击可看原图。
- alt 文本写明画面关键信息（左：侧面实拍，巡检安全态「安全·今天家里一切正常」+ 三项 [OK]；右：灶台私厨已确认 17 种食材并推荐「琥珀核桃仁」，食材齐·可直接做），符合无障碍图像要求。
- 图注明确来源与证据等级：两图均为原始手机录像抽帧、4:3 裁切 + 2× 放大，无生成内容；不把渲染参考写成真板实拍，也不用警告态做首屏主视觉。
- 修复后 `README.md` 全部链接/图片本地引用存在，0 缺失；不新增外部图片依赖或追踪像素。
- SOTA 路由：本地 `sota_search.py` 无截图审计专门技能（最高命中 `vio` / `inagc-writer` 均不覆盖本任务）；线上 `github/awesome-copilot@readme-blueprint-generator`（约 9.8K 安装）是一般 README 蓝图生成器，`beautify-github-readme` 安全分 87（低于 90 安装门槛）且无专门截图审计能力，故不安装；按 GitHub README 最佳实践（首屏放真实当前产品截图、统一规格、可点击原图、描述性 alt、图注标明证据边界）手工完成。
- 参考依据：GitHub Docs 图像 alt 文本规范（<https://docs.github.com/en/github-ae@latest/contributing/style-guide-and-content-model/style-guide>）；README 产品化与首屏 hero 视觉实践（<https://gist.github.com/lovelaced/cb84377758f5098a072164db3210fe2f>）；README 预览图模板（<https://github.com/maximosovsky/readme-guidelines>）。

## 4. 复算

```bash
python3 scripts/claims_lint.py
python3 - <<'PY'
import re, pathlib, hashlib
from PIL import Image
root = pathlib.Path('.')
txt = (root / 'README.md').read_text(encoding='utf-8')
refs = re.findall(r'(?:src|href)="([^"]+)"', txt) + re.findall(r'\]\(([^)]+)\)', txt)
missing = [r for r in refs if not r.startswith(('http', '#', 'mailto:')) and not (root / r.split('#')[0]).exists()]
assert not missing, missing
for p in ['assets/demo/board_side_safe_raw_20270101.jpg', 'assets/demo/board_cook_walnut_raw_20270101.jpg']:
    b = (root / p).read_bytes()
    assert Image.open(root / p).size == (1088, 816)
    print(p, len(b), hashlib.sha256(b).hexdigest())
print('local refs ok:', len(refs))
PY
```
