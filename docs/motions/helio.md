# 衔曦 · 日轮守夜人（helio）

把昨夜守住的一粒光，放到你手边。

在控制台选中衔曦，打开「动作库」按组点选试演。图板编号从左至右、从上至下；每格为片段 10%、30%、50%、70%、90% 时刻。帧号按 30 fps 计，含首尾。

“可打断”指片段开始后允许普通换姿、相同触摸重触发等的时间。真实请求立即覆盖；审批进场接静候，提交后等宿主，确认和结果服从事件时限。冷却用于自主选取，不限制手动试演。循环表示素材首尾可接，工作、等待与待机由调度器控制播放次数。

| 图板 | 组 · 动作 | 键 | 触发 | 秒 | 循环 | 可打断（秒） | 冷却（秒） | 工程帧 |
| --- | --- | --- | --- | ---: | :---: | ---: | ---: | ---: |
| [1 · 01](../../previews/motions/helio-1.jpg) | 核心 · 盘身听息 | `idle` | 启动、空闲换姿 | 5.8 | 可 | 0 | 0 | 1–175 |
| [1 · 02](../../previews/motions/helio-1.jpg) | 核心 · 前爪拨轮 | `working` | 开工、连续工作 | 2.8 | 可 | 0 | 0 | 176–260 |
| [1 · 03](../../previews/motions/helio-1.jpg) | 核心 · 反卷寻星 | `thinking` | 思考 | 3.6 | 可 | 0 | 0 | 261–369 |
| [1 · 04](../../previews/motions/helio-1.jpg) | 核心 · 双爪合闸 | `tool_running` | 工具执行 | 2 | 可 | 0 | 0 | 370–430 |
| [1 · 05](../../previews/motions/helio-1.jpg) | 核心 · 抬颌望笺 | `waiting` | 收到问题 | 3.2 | 可 | 0 | 0 | 431–527 |
| [1 · 06](../../previews/motions/helio-1.jpg) | 核心 · 敛须让席 | `approval_enter` | 审批进场 | 0.7 | 否 | 0 | 0 | 528–549 |
| [1 · 07](../../previews/motions/helio-1.jpg) | 核心 · 稳托静候 | `approval_hold` | 进场后等回执 | 2.4 | 可 | 0 | 0 | 550–622 |
| [1 · 08](../../previews/motions/helio-1.jpg) | 核心 · 颔首回执 | `approved` | 仅批准回执 | 1.2 | 否 | 0 | 0 | 623–659 |
| [1 · 09](../../previews/motions/helio-1.jpg) | 核心 · 昂首开冕 | `success` | 成功 | 1.8 | 否 | 0 | 0 | 660–714 |
| [1 · 10](../../previews/motions/helio-1.jpg) | 核心 · 拢回失日 | `failed` | 失败 | 1.9 | 否 | 0 | 0 | 715–772 |
| [1 · 11](../../previews/motions/helio-1.jpg) | 核心 · 垂须寻讯 | `offline` | 宿主标记离线 | 4.8 | 可 | 0 | 0 | 773–917 |
| [1 · 12](../../previews/motions/helio-1.jpg) | 核心 · 枕尾合睑 | `sleep` | 空闲入睡或宿主休眠 | 6 | 可 | 0 | 0 | 918–1098 |
| [1 · 13](../../previews/motions/helio-1.jpg) | 工作 · 校准背甲 | `working_1` | 开工、连续工作 | 3.6 | 否 | 1.98 | 18 | 1099–1207 |
| [1 · 14](../../previews/motions/helio-1.jpg) | 工作 · 拨针对刻 | `working_2` | 开工、连续工作 | 4.2 | 否 | 2.31 | 18 | 1208–1334 |
| [1 · 15](../../previews/motions/helio-1.jpg) | 工作 · 绕核巡查 | `working_3` | 开工、连续工作 | 3.2 | 否 | 1.76 | 18 | 1335–1431 |
| [2 · 16](../../previews/motions/helio-2.jpg) | 工作 · 双角定位 | `thinking_1` | 思考 | 3.6 | 否 | 1.98 | 18 | 1432–1540 |
| [2 · 17](../../previews/motions/helio-2.jpg) | 工作 · 逆拨复核 | `thinking_2` | 思考 | 4.2 | 否 | 2.31 | 18 | 1541–1667 |
| [2 · 18](../../previews/motions/helio-2.jpg) | 工作 · 侧听擒纵 | `thinking_3` | 思考 | 3.2 | 否 | 1.76 | 18 | 1668–1764 |
| [2 · 19](../../previews/motions/helio-2.jpg) | 工作 · 钳紧轴心 | `tool_running_1` | 工具执行 | 3.6 | 否 | 1.98 | 18 | 1765–1873 |
| [2 · 20](../../previews/motions/helio-2.jpg) | 工作 · 尾刃送件 | `tool_running_2` | 工具执行 | 4.2 | 否 | 2.31 | 18 | 1874–2000 |
| [2 · 21](../../previews/motions/helio-2.jpg) | 工作 · 咬合锁环 | `tool_running_3` | 工具执行 | 3.2 | 否 | 1.76 | 18 | 2001–2097 |
| [2 · 22](../../previews/motions/helio-2.jpg) | 生活 · 慢理游丝 | `life_1` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2098–2218 |
| [2 · 23](../../previews/motions/helio-2.jpg) | 生活 · 磨亮双角 | `life_2` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2219–2339 |
| [2 · 24](../../previews/motions/helio-2.jpg) | 生活 · 次第梳鳞 | `life_3` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2340–2460 |
| [2 · 25](../../previews/motions/helio-2.jpg) | 生活 · 翻腹晒光 | `life_4` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2461–2581 |
| [2 · 26](../../previews/motions/helio-2.jpg) | 生活 · 震甲喷嚏 | `life_5` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2582–2702 |
| [2 · 27](../../previews/motions/helio-2.jpg) | 生活 · 尾尖试水 | `life_6` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2703–2823 |
| [2 · 28](../../previews/motions/helio-2.jpg) | 生活 · 捕捉光斑 | `life_7` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2824–2944 |
| [2 · 29](../../previews/motions/helio-2.jpg) | 生活 · 伸爪呵欠 | `life_8` | 空闲生活池 | 4.6 | 否 | 2.76 | 100 | 2945–3083 |
| [2 · 30](../../previews/motions/helio-2.jpg) | 互动 · 额角蹭手 | `touch_head` | 触碰头部 | 1.6 | 否 | 0.64 | 0 | 3084–3132 |
| [3 · 31](../../previews/motions/helio-3.jpg) | 互动 · 护核松爪 | `touch_body` | 触碰身体 | 1.6 | 否 | 0.64 | 0 | 3133–3181 |
| [3 · 32](../../previews/motions/helio-3.jpg) | 互动 · 侧露腹甲 | `touch_side` | 触碰侧面、靠边 | 1.6 | 否 | 0.64 | 0 | 3182–3230 |
| [3 · 33](../../previews/motions/helio-3.jpg) | 互动 · 双须绕指 | `touch_repeat` | 短时连点 | 1.6 | 否 | 0.64 | 0 | 3231–3279 |
| [3 · 34](../../previews/motions/helio-3.jpg) | 互动 · 垂成问号 | `drag` | 拖起后保持 | 3 | 否 | 1.2 | 0 | 3280–3370 |
| [3 · 35](../../previews/motions/helio-3.jpg) | 互动 · 尾刃卸力 | `land` | 放下缓冲 | 1.6 | 否 | 0.64 | 0 | 3371–3419 |
| [3 · 36](../../previews/motions/helio-3.jpg) | 结果 · 掌中赠曦 | `success_1` | 成功 | 2.3 | 否 | 2.024 | 8 | 3420–3489 |
| [3 · 37](../../previews/motions/helio-3.jpg) | 结果 · 跃过日轮 | `success_2` | 成功 | 3.2 | 否 | 2.816 | 8 | 3490–3586 |
| [3 · 38](../../previews/motions/helio-3.jpg) | 结果 · 卡齿倒转 | `failed_1` | 失败 | 2.3 | 否 | 2.024 | 8 | 3587–3656 |
| [3 · 39](../../previews/motions/helio-3.jpg) | 结果 · 探看暗核 | `failed_2` | 失败 | 2.3 | 否 | 2.024 | 8 | 3657–3726 |
| [3 · 40](../../previews/motions/helio-3.jpg) | 过渡 · 游丝初醒 | `wake` | 睡醒、久别重逢 | 1.3 | 否 | 0.546 | 0 | 3727–3766 |
| [3 · 41](../../previews/motions/helio-3.jpg) | 过渡 · 收身凝神 | `focus` | 开始任务 | 1.3 | 否 | 0.546 | 0 | 3767–3806 |
| [3 · 42](../../previews/motions/helio-3.jpg) | 过渡 · 合盖收工 | `settle` | 收工回到空闲 | 1.3 | 否 | 0.546 | 0 | 3807–3846 |
| [3 · 43](../../previews/motions/helio-3.jpg) | 彩蛋 · 日食归环 | `secret_1` | 低频彩蛋或连续触碰 | 6 | 否 | 4.32 | 1200 | 3847–4027 |
| [3 · 44](../../previews/motions/helio-3.jpg) | 彩蛋 · 游丝缀星 | `secret_2` | 低频彩蛋或连续触碰 | 5.3 | 否 | 3.816 | 1200 | 4028–4187 |
| [3 · 45](../../previews/motions/helio-3.jpg) | 彩蛋 · 落鳞复拾 | `secret_3` | 低频彩蛋或连续触碰 | 5.5 | 否 | 3.96 | 1200 | 4188–4353 |

另列：[破界实录](../../previews/Orbit-arrival.mp4) · 5.2 秒，Blender 工程帧 4354–4510。独立登场不参与常规动作计数、随机调度或审批。
