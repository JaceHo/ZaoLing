# 灶灵 ZaoLing · 松果 CAM 上的厨房 Agent（松果CAM × MiniCPM 火种计划 S2）
# 对外品牌：灶灵 ZaoLing；项目目录 zaoling（板端 app id 保留 zaoling，Python 包保留 kitchen）。
# 主句：多功能厨房 Agent，巡检、烹饪、语音助理。灶灵，您的家庭厨房智能助理。安全巡检，烹饪教学，语音问答。
# 三个本事对应：巡检模式「灶台哨兵」（安全巡检·双模式时序安全盯防）、烹饪模式「灶台私厨」
# （烹饪教学·料理教学与食材决策）、语音模式（语音问答·自由问答，问完自动回到进入前模式）。

from .http_ssl import ensure_ca_bundle as _ensure_ca_bundle

# 在任何网络请求建立 SSL context 之前兜底 CA bundle（板端默认 verify path 可能缺 cert）
_ensure_ca_bundle()
