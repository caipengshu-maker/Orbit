# 团子 · 陶瓷穿山甲（mochi）

慢热，喜欢从盔甲的缝隙里偷看。

在控制台选中团子，打开「动作库」按组点选试演。图板编号从左至右、从上至下；每格为片段 10%、30%、50%、70%、90% 时刻。帧号按 30 fps 计，含首尾。

“可打断”指片段开始后允许普通换姿、相同触摸重触发等的时间。真实请求立即覆盖；审批进场接静候，提交后等宿主，确认和结果服从事件时限。冷却用于自主选取，不限制手动试演。循环表示素材首尾可接，工作、等待与待机由调度器控制播放次数。

| 图板 | 组 · 动作 | 键 | 触发 | 秒 | 循环 | 可打断（秒） | 冷却（秒） | 工程帧 |
| --- | --- | --- | --- | ---: | :---: | ---: | ---: | ---: |
| [1 · 01](../../previews/motions/mochi-1.jpg) | 核心 · 鼻尖问风 | `idle` | 启动、空闲换姿 | 5.8 | 可 | 0 | 0 | 1–175 |
| [1 · 02](../../previews/motions/mochi-1.jpg) | 核心 · 覆甲巡读 | `working` | 开工、连续工作 | 2.8 | 可 | 0 | 0 | 176–260 |
| [1 · 03](../../previews/motions/mochi-1.jpg) | 核心 · 单眼数鳞 | `thinking` | 思考 | 3.6 | 可 | 0 | 0 | 261–369 |
| [1 · 04](../../previews/motions/mochi-1.jpg) | 核心 · 刨土找线 | `tool_running` | 工具执行 | 2 | 可 | 0 | 0 | 370–430 |
| [1 · 05](../../previews/motions/mochi-1.jpg) | 核心 · 侧盖微开 | `waiting` | 收到问题 | 3.2 | 可 | 0 | 0 | 431–527 |
| [1 · 06](../../previews/motions/mochi-1.jpg) | 核心 · 拱起示意 | `approval_enter` | 审批进场 | 0.7 | 否 | 0 | 0 | 528–549 |
| [1 · 07](../../previews/motions/mochi-1.jpg) | 核心 · 抬鼻静候 | `approval_hold` | 进场后等回执 | 2.4 | 可 | 0 | 0 | 550–622 |
| [1 · 08](../../previews/motions/mochi-1.jpg) | 核心 · 额甲轻碰 | `approved` | 仅批准回执 | 1.2 | 否 | 0 | 0 | 623–659 |
| [1 · 09](../../previews/motions/mochi-1.jpg) | 核心 · 成球弹起 | `success` | 成功 | 1.8 | 否 | 0 | 0 | 660–714 |
| [1 · 10](../../previews/motions/mochi-1.jpg) | 核心 · 缩脸护鼻 | `failed` | 失败 | 1.9 | 否 | 0 | 0 | 715–772 |
| [1 · 11](../../previews/motions/mochi-1.jpg) | 核心 · 尾椎探测 | `offline` | 宿主标记离线 | 4.8 | 可 | 0 | 0 | 773–917 |
| [1 · 12](../../previews/motions/mochi-1.jpg) | 核心 · 背甲合眠 | `sleep` | 空闲入睡或宿主休眠 | 6 | 可 | 0 | 0 | 918–1098 |
| [1 · 13](../../previews/motions/mochi-1.jpg) | 工作 · 收拢散页 | `working_1` | 开工、连续工作 | 3.6 | 否 | 1.98 | 18 | 1099–1207 |
| [1 · 14](../../previews/motions/mochi-1.jpg) | 工作 · 匍匐查缝 | `working_2` | 开工、连续工作 | 4.2 | 否 | 2.31 | 18 | 1208–1334 |
| [1 · 15](../../previews/motions/mochi-1.jpg) | 工作 · 小步搬运 | `working_3` | 开工、连续工作 | 3.2 | 否 | 1.76 | 18 | 1335–1431 |
| [2 · 16](../../previews/motions/mochi-2.jpg) | 工作 · 侧压听针 | `thinking_1` | 思考 | 3.6 | 否 | 1.98 | 18 | 1432–1540 |
| [2 · 17](../../previews/motions/mochi-2.jpg) | 工作 · 顺次量角 | `thinking_2` | 思考 | 4.2 | 否 | 2.31 | 18 | 1541–1667 |
| [2 · 18](../../previews/motions/mochi-2.jpg) | 工作 · 立甲凝望 | `thinking_3` | 思考 | 3.2 | 否 | 1.76 | 18 | 1668–1764 |
| [2 · 19](../../previews/motions/mochi-2.jpg) | 工作 · 交爪筛砂 | `tool_running_1` | 工具执行 | 3.6 | 否 | 1.98 | 18 | 1765–1873 |
| [2 · 20](../../previews/motions/mochi-2.jpg) | 工作 · 尾锤落印 | `tool_running_2` | 工具执行 | 4.2 | 否 | 2.31 | 18 | 1874–2000 |
| [2 · 21](../../previews/motions/mochi-2.jpg) | 工作 · 压爪绞盘 | `tool_running_3` | 工具执行 | 3.2 | 否 | 1.76 | 18 | 2001–2097 |
| [2 · 22](../../previews/motions/mochi-2.jpg) | 生活 · 开甲晒背 | `life_1` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2098–2218 |
| [2 · 23](../../previews/motions/mochi-2.jpg) | 生活 · 前爪擦鼻 | `life_2` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2219–2339 |
| [2 · 24](../../previews/motions/mochi-2.jpg) | 生活 · 倚壳打盹 | `life_3` | 空闲生活池 | 5.2 | 否 | 3.12 | 100 | 2340–2496 |
| [2 · 25](../../previews/motions/mochi-2.jpg) | 生活 · 伸腰撑盖 | `life_4` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2497–2617 |
| [2 · 26](../../previews/motions/mochi-2.jpg) | 生活 · 卷尾挠痒 | `life_5` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2618–2738 |
| [2 · 27](../../previews/motions/mochi-2.jpg) | 生活 · 闻到糖了 | `life_6` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2739–2859 |
| [2 · 28](../../previews/motions/mochi-2.jpg) | 生活 · 单爪试温 | `life_7` | 空闲生活池 | 4 | 否 | 2.4 | 100 | 2860–2980 |
| [2 · 29](../../previews/motions/mochi-2.jpg) | 生活 · 抱鼻摇摆 | `life_8` | 空闲生活池 | 4.6 | 否 | 2.76 | 100 | 2981–3119 |
| [2 · 30](../../previews/motions/mochi-2.jpg) | 互动 · 缩颈眯眼 | `touch_head` | 触碰头部 | 1.6 | 否 | 0.64 | 0 | 3120–3168 |
| [3 · 31](../../previews/motions/mochi-3.jpg) | 互动 · 开合护盖 | `touch_body` | 触碰身体 | 1.6 | 否 | 0.64 | 0 | 3169–3217 |
| [3 · 32](../../previews/motions/mochi-3.jpg) | 互动 · 尾梢挡手 | `touch_side` | 触碰侧面、靠边 | 1.6 | 否 | 0.64 | 0 | 3218–3266 |
| [3 · 33](../../previews/motions/mochi-3.jpg) | 互动 · 害羞抱成球 | `touch_repeat` | 短时连点 | 1.6 | 否 | 0.64 | 0 | 3267–3315 |
| [3 · 34](../../previews/motions/mochi-3.jpg) | 互动 · 四爪内收 | `drag` | 拖起后保持 | 2.4 | 否 | 0.96 | 0 | 3316–3388 |
| [3 · 35](../../previews/motions/mochi-3.jpg) | 互动 · 滚晃立稳 | `land` | 放下缓冲 | 1.6 | 否 | 0.64 | 0 | 3389–3437 |
| [3 · 36](../../previews/motions/mochi-3.jpg) | 结果 · 开甲露笑 | `success_1` | 成功 | 2.3 | 否 | 2.024 | 8 | 3438–3507 |
| [3 · 37](../../previews/motions/mochi-3.jpg) | 结果 · 转盖庆功 | `success_2` | 成功 | 2.3 | 否 | 2.024 | 8 | 3508–3577 |
| [3 · 38](../../previews/motions/mochi-3.jpg) | 结果 · 伏地埋脸 | `failed_1` | 失败 | 2.3 | 否 | 2.024 | 8 | 3578–3647 |
| [3 · 39](../../previews/motions/mochi-3.jpg) | 结果 · 尾巴打滑 | `failed_2` | 失败 | 2.3 | 否 | 2.024 | 8 | 3648–3717 |
| [3 · 40](../../previews/motions/mochi-3.jpg) | 过渡 · 先露鼻尖 | `wake` | 睡醒、久别重逢 | 1.3 | 否 | 0.546 | 0 | 3718–3757 |
| [3 · 41](../../previews/motions/mochi-3.jpg) | 过渡 · 撑爪前倾 | `focus` | 开始任务 | 1.3 | 否 | 0.546 | 0 | 3758–3797 |
| [3 · 42](../../previews/motions/mochi-3.jpg) | 过渡 · 收拢肩甲 | `settle` | 收工回到空闲 | 1.3 | 否 | 0.546 | 0 | 3798–3837 |
| [3 · 43](../../previews/motions/mochi-3.jpg) | 彩蛋 · 合甲滚一圈 | `secret_1` | 低频彩蛋或连续触碰 | 5.6 | 否 | 4.032 | 1200 | 3838–4006 |
| [3 · 44](../../previews/motions/mochi-3.jpg) | 彩蛋 · 开缝偷看 | `secret_2` | 低频彩蛋或连续触碰 | 6 | 否 | 4.32 | 1200 | 4007–4187 |
| [3 · 45](../../previews/motions/mochi-3.jpg) | 彩蛋 · 不倒翁起身 | `secret_3` | 低频彩蛋或连续触碰 | 5.3 | 否 | 3.816 | 1200 | 4188–4347 |
