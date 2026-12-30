# Orbit · 行为调度回放

纯逻辑模拟，未启动桌面端或公司工具，不计为实机运行时间。每只以固定种子 186080940、时钟步长 100 ms，运行七段各 30 分钟与一段 8 小时回放。输入均为虚构事件；为观察长时间安静等待，专用测试请求的有效期刻意延长至 30 分 5 秒，不改变产品的超时设置。

显著动作按非静候片段计，扣除必须的请求、询问、确认、进场专注与收工过渡。相邻重复指连续两次显著动作选择同一键，间隔按它们的开始时刻计算；不把审批等待、休眠呼吸等基础循环计入。8 小时轨迹包括固定的外部触发和打断；抢占与恢复分别按新请求、离开请求或批准状态计。每轮包含提交后批准、撤回、超时及单选，重复点击不能再提交。常规短工具连发每秒 10 个事件，持续工具每秒 2 条进度。

重新生成：`node scripts/simulate.mjs`。汇总数据见 [simulation.json](simulation.json)。各行角色链接为逐次调度轨迹，列为毫秒、宿主状态、片段、原因、是否静候。

8 小时混合回放中，自动换姿、生活动作和彩蛋之间的最短间隔为 12 秒。宿主结果到达会直接打断当前表演，不受自主动作的间隔限制。各场景最短自主间隔见 `shortestAutonomousMs`，距前一显著动作不足 8 秒就收到结果的次数见 `resultBreaks`。

|伙伴|场景|事件|调度变化|显著动作|种类|相邻重复|最短间隔 (秒)|抢占 / 恢复 / 确认|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|[pip](simulation-pip.json)|空闲|0|35|17|10|0|27.8|0 / 0 / 0|
|[pip](simulation-pip.json)|持续工作|1|119|59|4|0|21.1|0 / 0 / 0|
|[pip](simulation-pip.json)|持续思考|1|119|59|4|0|21.1|0 / 0 / 0|
|[pip](simulation-pip.json)|持续工具|3601|120|60|4|0|21.1|0 / 0 / 0|
|[pip](simulation-pip.json)|短工具连发|18001|121|60|8|0|20.2|0 / 0 / 0|
|[pip](simulation-pip.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[pip](simulation-pip.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[pip](simulation-pip.json)|交替工作与抢占|3240|1940|797|30|0|1.1|96 / 96 / 24|
|[forge](simulation-forge.json)|空闲|0|21|10|9|0|36.9|0 / 0 / 0|
|[forge](simulation-forge.json)|持续工作|1|93|46|4|0|28.8|0 / 0 / 0|
|[forge](simulation-forge.json)|持续思考|1|93|46|4|0|28.9|0 / 0 / 0|
|[forge](simulation-forge.json)|持续工具|3601|93|46|4|0|28.8|0 / 0 / 0|
|[forge](simulation-forge.json)|短工具连发|18001|93|46|8|0|27.1|0 / 0 / 0|
|[forge](simulation-forge.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[forge](simulation-forge.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[forge](simulation-forge.json)|交替工作与抢占|3240|1411|528|30|0|1.6|96 / 96 / 24|
|[luma](simulation-luma.json)|空闲|0|17|8|8|0|38.9|0 / 0 / 0|
|[luma](simulation-luma.json)|持续工作|1|85|42|4|0|31.5|0 / 0 / 0|
|[luma](simulation-luma.json)|持续思考|1|85|42|4|0|31.6|0 / 0 / 0|
|[luma](simulation-luma.json)|持续工具|3601|87|43|4|0|31.5|0 / 0 / 0|
|[luma](simulation-luma.json)|短工具连发|18001|85|42|8|0|31.5|0 / 0 / 0|
|[luma](simulation-luma.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[luma](simulation-luma.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[luma](simulation-luma.json)|交替工作与抢占|3240|1275|456|30|0|0.7|96 / 96 / 24|
|[beat](simulation-beat.json)|空闲|0|47|23|10|0|24.8|0 / 0 / 0|
|[beat](simulation-beat.json)|持续工作|1|133|66|4|0|18.9|0 / 0 / 0|
|[beat](simulation-beat.json)|持续思考|1|132|66|4|0|19.2|0 / 0 / 0|
|[beat](simulation-beat.json)|持续工具|3601|134|67|4|0|18.9|0 / 0 / 0|
|[beat](simulation-beat.json)|短工具连发|18001|133|66|8|0|17.8|0 / 0 / 0|
|[beat](simulation-beat.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[beat](simulation-beat.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[beat](simulation-beat.json)|交替工作与抢占|3240|2194|934|30|0|1.3|96 / 96 / 24|
|[ink](simulation-ink.json)|空闲|0|33|16|10|0|27.9|0 / 0 / 0|
|[ink](simulation-ink.json)|持续工作|1|119|59|4|0|21.3|0 / 0 / 0|
|[ink](simulation-ink.json)|持续思考|1|119|59|4|0|21.3|0 / 0 / 0|
|[ink](simulation-ink.json)|持续工具|3601|119|59|4|0|21.2|0 / 0 / 0|
|[ink](simulation-ink.json)|短工具连发|18001|119|59|8|0|21.2|0 / 0 / 0|
|[ink](simulation-ink.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[ink](simulation-ink.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[ink](simulation-ink.json)|交替工作与抢占|3240|1914|788|30|0|1.7|96 / 96 / 24|
|[fold](simulation-fold.json)|空闲|0|23|11|9|0|36.8|0 / 0 / 0|
|[fold](simulation-fold.json)|持续工作|1|97|48|4|0|27.3|0 / 0 / 0|
|[fold](simulation-fold.json)|持续思考|1|97|48|4|0|27.4|0 / 0 / 0|
|[fold](simulation-fold.json)|持续工具|3601|97|48|4|0|27.3|0 / 0 / 0|
|[fold](simulation-fold.json)|短工具连发|18001|97|48|8|0|27.3|0 / 0 / 0|
|[fold](simulation-fold.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[fold](simulation-fold.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[fold](simulation-fold.json)|交替工作与抢占|3240|1485|561|30|0|0.5|96 / 96 / 24|
|[mochi](simulation-mochi.json)|空闲|0|19|9|8|0|38.5|0 / 0 / 0|
|[mochi](simulation-mochi.json)|持续工作|1|87|43|4|0|31|0 / 0 / 0|
|[mochi](simulation-mochi.json)|持续思考|1|87|43|4|0|31.1|0 / 0 / 0|
|[mochi](simulation-mochi.json)|持续工具|3601|87|43|4|0|31|0 / 0 / 0|
|[mochi](simulation-mochi.json)|短工具连发|18001|87|43|8|0|29.3|0 / 0 / 0|
|[mochi](simulation-mochi.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[mochi](simulation-mochi.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[mochi](simulation-mochi.json)|交替工作与抢占|3240|1295|473|30|0|0.4|96 / 96 / 24|
|[nova](simulation-nova.json)|空闲|0|19|9|9|0|36.9|0 / 0 / 0|
|[nova](simulation-nova.json)|持续工作|1|87|43|4|0|30.5|0 / 0 / 0|
|[nova](simulation-nova.json)|持续思考|1|88|44|4|0|30.5|0 / 0 / 0|
|[nova](simulation-nova.json)|持续工具|3601|89|44|4|0|30.4|0 / 0 / 0|
|[nova](simulation-nova.json)|短工具连发|18001|89|44|8|0|30.4|0 / 0 / 0|
|[nova](simulation-nova.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[nova](simulation-nova.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[nova](simulation-nova.json)|交替工作与抢占|3240|1337|493|29|0|1|96 / 96 / 24|
|[mio](simulation-mio.json)|空闲|0|17|8|8|0|40.1|0 / 0 / 0|
|[mio](simulation-mio.json)|持续工作|1|85|42|4|0|32.1|0 / 0 / 0|
|[mio](simulation-mio.json)|持续思考|1|85|42|4|0|32.1|0 / 0 / 0|
|[mio](simulation-mio.json)|持续工具|3601|85|42|4|0|32|0 / 0 / 0|
|[mio](simulation-mio.json)|短工具连发|18001|85|42|8|0|32.1|0 / 0 / 0|
|[mio](simulation-mio.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[mio](simulation-mio.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[mio](simulation-mio.json)|交替工作与抢占|3240|1238|443|29|0|0.5|96 / 96 / 24|
|[zip](simulation-zip.json)|空闲|0|45|22|9|0|23.8|0 / 0 / 0|
|[zip](simulation-zip.json)|持续工作|1|137|68|4|0|18.7|0 / 0 / 0|
|[zip](simulation-zip.json)|持续思考|1|135|67|4|0|18.2|0 / 0 / 0|
|[zip](simulation-zip.json)|持续工具|3601|137|68|4|0|18.2|0 / 0 / 0|
|[zip](simulation-zip.json)|短工具连发|18001|137|68|8|0|18.1|0 / 0 / 0|
|[zip](simulation-zip.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[zip](simulation-zip.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[zip](simulation-zip.json)|交替工作与抢占|3240|2224|957|30|0|1.4|96 / 96 / 24|
|[helio](simulation-helio.json)|空闲|0|19|9|8|0|38.1|0 / 0 / 0|
|[helio](simulation-helio.json)|持续工作|1|87|43|4|0|30.8|0 / 0 / 0|
|[helio](simulation-helio.json)|持续思考|1|87|43|4|0|30.9|0 / 0 / 0|
|[helio](simulation-helio.json)|持续工具|3601|89|44|4|0|30.8|0 / 0 / 0|
|[helio](simulation-helio.json)|短工具连发|18001|88|44|8|0|29.9|0 / 0 / 0|
|[helio](simulation-helio.json)|等待回答|1|2|0|0|0|—|0 / 0 / 0|
|[helio](simulation-helio.json)|审批等待|1|2|0|0|0|—|0 / 0 / 0|
|[helio](simulation-helio.json)|交替工作与抢占|3240|1310|475|30|0|0.1|96 / 96 / 24|
