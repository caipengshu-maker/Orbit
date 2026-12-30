# 铸仔 · 履带工程师（forge）

拧紧最后一颗螺丝，才愿意碰爪收工。

在控制台选中铸仔，打开「动作库」按组点选试演。图板编号从左至右、从上至下；每格为片段 10%、30%、50%、70%、90% 时刻。帧号按 30 fps 计，含首尾。

“可打断”指片段开始后允许普通换姿、相同触摸重触发等的时间。真实请求立即覆盖；审批进场接静候，提交后等宿主，确认和结果服从事件时限。冷却用于自主选取，不限制手动试演。循环表示素材首尾可接，工作、等待与待机由调度器控制播放次数。

| 图板 | 组 · 动作 | 键 | 触发 | 秒 | 循环 | 可打断（秒） | 冷却（秒） | 工程帧 |
| --- | --- | --- | --- | ---: | :---: | ---: | ---: | ---: |
| [1 · 01](../../previews/motions/forge-1.jpg) | 核心 · 先看再歪头 | `idle` | 启动、空闲换姿 | 5.8 | 可 | 0 | 0 | 1–175 |
| [1 · 02](../../previews/motions/forge-1.jpg) | 核心 · 对位双推 | `working` | 开工、连续工作 | 2.8 | 可 | 0 | 0 | 176–260 |
| [1 · 03](../../previews/motions/forge-1.jpg) | 核心 · 挑眉试夹 | `thinking` | 思考 | 3.6 | 可 | 0 | 0 | 261–369 |
| [1 · 04](../../previews/motions/forge-1.jpg) | 核心 · 夹紧回拖 | `tool_running` | 工具执行 | 2 | 可 | 0 | 0 | 370–430 |
| [1 · 05](../../previews/motions/forge-1.jpg) | 核心 · 举爪询问 | `waiting` | 收到问题 | 3.2 | 可 | 0 | 0 | 431–527 |
| [1 · 06](../../previews/motions/forge-1.jpg) | 核心 · 压簧抬爪 | `approval_enter` | 审批进场 | 0.7 | 否 | 0 | 0 | 528–549 |
| [1 · 07](../../previews/motions/forge-1.jpg) | 核心 · 稳稳托住 | `approval_hold` | 进场后等回执 | 2.4 | 可 | 0 | 0 | 550–622 |
| [1 · 08](../../previews/motions/forge-1.jpg) | 核心 · 回执敬礼 | `approved` | 仅批准回执 | 1.2 | 否 | 0 | 0 | 623–659 |
| [1 · 09](../../previews/motions/forge-1.jpg) | 核心 · 履带弹跳 | `success` | 成功 | 1.8 | 否 | 0 | 0 | 660–714 |
| [1 · 10](../../previews/motions/forge-1.jpg) | 核心 · 松爪叹气 | `failed` | 失败 | 1.9 | 否 | 0 | 0 | 715–772 |
| [1 · 11](../../previews/motions/forge-1.jpg) | 核心 · 搜寻频道 | `offline` | 宿主标记离线 | 4.8 | 可 | 0 | 0 | 773–917 |
| [1 · 12](../../previews/motions/forge-1.jpg) | 核心 · 缩臂打盹 | `sleep` | 空闲入睡或宿主休眠 | 6 | 可 | 0 | 0 | 918–1098 |
| [1 · 13](../../previews/motions/forge-1.jpg) | 工作 · 测量上下缘 | `working_1` | 开工、连续工作 | 3.6 | 否 | 1.98 | 18 | 1099–1207 |
| [1 · 14](../../previews/motions/forge-1.jpg) | 工作 · 承重调平 | `working_2` | 开工、连续工作 | 4.2 | 否 | 2.31 | 18 | 1208–1334 |
| [1 · 15](../../previews/motions/forge-1.jpg) | 工作 · 弧线描边 | `working_3` | 开工、连续工作 | 3.2 | 否 | 1.76 | 18 | 1335–1431 |
| [2 · 16](../../previews/motions/forge-2.jpg) | 工作 · 低头读仪表 | `thinking_1` | 思考 | 3.6 | 否 | 1.98 | 18 | 1432–1540 |
| [2 · 17](../../previews/motions/forge-2.jpg) | 工作 · 天线三角定位 | `thinking_2` | 思考 | 4.2 | 否 | 2.31 | 18 | 1541–1667 |
| [2 · 18](../../previews/motions/forge-2.jpg) | 工作 · 掂量零件 | `thinking_3` | 思考 | 3.2 | 否 | 1.76 | 18 | 1668–1764 |
| [2 · 19](../../previews/motions/forge-2.jpg) | 工作 · 拧紧六角帽 | `tool_running_1` | 工具执行 | 3.6 | 否 | 1.98 | 18 | 1765–1873 |
| [2 · 20](../../previews/motions/forge-2.jpg) | 工作 · 分步棘轮 | `tool_running_2` | 工具执行 | 4.2 | 否 | 2.31 | 18 | 1874–2000 |
| [2 · 21](../../previews/motions/forge-2.jpg) | 工作 · 锤击铆钉 | `tool_running_3` | 工具执行 | 3.2 | 否 | 1.76 | 18 | 2001–2097 |
| [2 · 22](../../previews/motions/forge-2.jpg) | 生活 · 夹爪自检 | `life_1` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2098–2218 |
| [2 · 23](../../previews/motions/forge-2.jpg) | 生活 · 擦拭面罩 | `life_2` | 空闲生活池 | 4.8 | 否 | 2.88 | 100 | 2219–2363 |
| [2 · 24](../../previews/motions/forge-2.jpg) | 生活 · 甩掉砂砾 | `life_3` | 空闲生活池 | 3.2 | 否 | 1.92 | 100 | 2364–2460 |
| [2 · 25](../../previews/motions/forge-2.jpg) | 生活 · 校正天线 | `life_4` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2461–2581 |
| [2 · 26](../../previews/motions/forge-2.jpg) | 生活 · 懒腰升架 | `life_5` | 空闲生活池 | 5.2 | 否 | 3.12 | 100 | 2582–2738 |
| [2 · 27](../../previews/motions/forge-2.jpg) | 生活 · 轻敲电表 | `life_6` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2739–2859 |
| [2 · 28](../../previews/motions/forge-2.jpg) | 生活 · 枕着手臂 | `life_7` | 空闲生活池 | 5.7 | 否 | 3.42 | 100 | 2860–3031 |
| [2 · 29](../../previews/motions/forge-2.jpg) | 生活 · 转腕亮徽章 | `life_8` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 3032–3152 |
| [2 · 30](../../previews/motions/forge-2.jpg) | 互动 · 收下摸头 | `touch_head` | 触碰头部 | 1.8 | 否 | 0.72 | 0 | 3153–3207 |
| [3 · 31](../../previews/motions/forge-3.jpg) | 互动 · 弹簧压缩 | `touch_body` | 触碰身体 | 1.6 | 否 | 0.64 | 0 | 3208–3256 |
| [3 · 32](../../previews/motions/forge-3.jpg) | 互动 · 转身找手 | `touch_side` | 触碰侧面、靠边 | 1.6 | 否 | 0.64 | 0 | 3257–3305 |
| [3 · 33](../../previews/motions/forge-3.jpg) | 互动 · 憋笑咧嘴 | `touch_repeat` | 短时连点 | 1.6 | 否 | 0.64 | 0 | 3306–3354 |
| [3 · 34](../../previews/motions/forge-3.jpg) | 互动 · 提梁悬吊 | `drag` | 拖起后保持 | 2.4 | 否 | 0.96 | 0 | 3355–3427 |
| [3 · 35](../../previews/motions/forge-3.jpg) | 互动 · 履带承重 | `land` | 放下缓冲 | 1.2 | 否 | 0.48 | 0 | 3428–3464 |
| [3 · 36](../../previews/motions/forge-3.jpg) | 结果 · 完工碰爪 | `success_1` | 成功 | 2.1 | 否 | 1.848 | 8 | 3465–3528 |
| [3 · 37](../../previews/motions/forge-3.jpg) | 结果 · 扬起巡逻旗 | `success_2` | 成功 | 2.3 | 否 | 2.024 | 8 | 3529–3598 |
| [3 · 38](../../previews/motions/forge-3.jpg) | 结果 · 螺母卡住 | `failed_1` | 失败 | 2.3 | 否 | 2.024 | 8 | 3599–3668 |
| [3 · 39](../../previews/motions/forge-3.jpg) | 结果 · 气压不足 | `failed_2` | 失败 | 2.3 | 否 | 2.024 | 8 | 3669–3738 |
| [3 · 40](../../previews/motions/forge-3.jpg) | 过渡 · 满电开机 | `wake` | 睡醒、久别重逢 | 1.3 | 否 | 0.546 | 0 | 3739–3778 |
| [3 · 41](../../previews/motions/forge-3.jpg) | 过渡 · 伸臂待命 | `focus` | 开始任务 | 1.3 | 否 | 0.546 | 0 | 3779–3818 |
| [3 · 42](../../previews/motions/forge-3.jpg) | 过渡 · 收臂归位 | `settle` | 收工回到空闲 | 1.3 | 否 | 0.546 | 0 | 3819–3858 |
| [3 · 43](../../previews/motions/forge-3.jpg) | 彩蛋 · 抛接螺母 | `secret_1` | 低频彩蛋或连续触碰 | 5.1 | 否 | 3.672 | 1200 | 3859–4012 |
| [3 · 44](../../previews/motions/forge-3.jpg) | 彩蛋 · 小旗指挥官 | `secret_2` | 低频彩蛋或连续触碰 | 4.3 | 否 | 3.096 | 1200 | 4013–4142 |
| [3 · 45](../../previews/motions/forge-3.jpg) | 彩蛋 · 抹布遮眼 | `secret_3` | 低频彩蛋或连续触碰 | 5.2 | 否 | 3.744 | 1200 | 4143–4299 |
