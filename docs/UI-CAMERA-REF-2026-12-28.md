# 板端 / 远控「做菜步骤」相机视图参考图（2026-12-28）

用途：给做菜步骤页、烹饪页与远程控制页补一组**参考截图**，相机视图分别展示「锅里有菜」和「空锅 / 相机空态」，用于文档、分镜参考与界面评审。

> 诚实边界：`board_*_ref_*.png` 由 `kitchen/board_ui.py` 的真实 640×480 布局代码渲染（Pillow 模拟 maix 画布，368×276 实时预览区）；相机画面来自用户提供的两张实拍图，**不是真板新采集的帧**。`control_*_ref_*.png` 是在 `assets/demo/live_control_wide_20261228.png` 上合成的参考图，右侧快捷菜单按当前板端页面同步重画，底部状态行已标注「参考合成画面 · 非真板实拍」。空锅视图裁自 `assets/demo/live_board_screen_20261228.jpg` 的 368×276 相机预览（12-28 真板巡检帧）。

## 用户提供的相机参考图（原图副本）

| 文件 | 说明 |
|---|---|
| `assets/demo/ref_kitchen_dish_stir_20261228.jpg` | 用户图 1：锅中有菜，手持勺子在锅中搅拌 |
| `assets/demo/ref_kitchen_dish_spatula_20261228.jpg` | 用户图 2：锅中有菜 + 紫色锅铲，无人手 |

## 参考截图

| 文件 | 规格 | 内容 |
|---|---|---|
| `assets/demo/board_cook_step_dish_ref_20261228.png` | 640×480 | 板端做菜步骤页「第 6 / 7 步」，左侧 368×276 相机视图 = 图 1（锅中有菜） |
| `assets/demo/board_cook_step_empty_ref_20261228.png` | 640×480 | 同一做菜步骤页，相机视图 = 空锅（12-28 巡检帧预览） |
| `assets/demo/board_recipe_dish_ref_20261228.png` | 640×480 | 板端烹饪首页 / 推荐页，相机视图 = 图 2（锅中有菜 + 锅铲） |
| `assets/demo/board_recipe_empty_ref_20261228.png` | 640×480 | 板端烹饪首页空态：无实时帧，占位「把食材放到镜头下…」 |
| `assets/demo/control_cook_step_dish_ref_20261228.png` | 900×497 | 管理台远程控制页合成：做菜步骤 + 锅中有菜相机视图 |
| `assets/demo/control_cook_step_empty_ref_20261228.png` | 900×497 | 管理台远程控制页合成：做菜步骤 + 空锅相机视图 |
| `assets/demo/control_recipe_dish_ref_20261228.png` | 900×497 | 管理台远程控制页合成：烹饪推荐页 + 锅中有菜相机视图 |
| `assets/demo/control_recipe_empty_ref_20261228.png` | 900×497 | 管理台远程控制页合成：烹饪空态 |

## 复现

临时渲染脚本：`/Users/jace/cowork/scratch/zaoling-ui-ref/render_ui_refs.py`、`composite_control.py`（未入库；所用菜谱步骤来自 `kitchen/recipes.json` 的「西红柿炒鸡蛋」真值）。
