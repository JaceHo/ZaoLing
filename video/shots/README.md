# 真拍镜头替换目录

按分镜编号放入 `01.mp4` … `09.mp4`（或同编号图片）后，运行：

```bash
/opt/homebrew/opt/python@3.12/bin/python3.12 scripts/make_demo_animatic.py
```

当前已自动检测到的整段替换：`01.mp4`、`07.mp4`、`09.mp4`。
未放入的段继续使用 `video/slides/` 的自动分镜卡。
08 默认分段：前 8s 管理台事件链 + 后 10s 自动生成的架构一页图（`assets/demo/architecture_one_pager.png`，无需提供）；放入 `08_a.mp4` 可只替换前 8s 证据镜头，放入 `08.mp4` 可整段 18s 替换。
2026-12-27 真实素材来源/裁剪/隐私排除见 `docs/DESKTOP-MEDIA-INGEST-2026-12-27.md`；素材缺口与验收口径见 `docs/VIDEO-SHOT-PROVIDE-AUDIT-2026-12-27.md`。
注意：`docs/DEMO-SCRIPT.md` 约束手机远程确认=规划中、真机内置麦声学打断=2026-12-27 复测未通过。
