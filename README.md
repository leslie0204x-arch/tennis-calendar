# 网球赛事日历 V0.4
个人网球观赛计划，支持 Apple 日历订阅。年度赛事来自 TennisData；单场赛程来自 Tennis API。公开发布任何第三方数据前请确认相应许可；如不允许，直接订阅原始日历。

## 使用
- 已订阅日历不需要更改地址；年度综合：tour.ics，ATP：atp.ics，WTA：wta.ics，四大满贯：grand-slams.ics，单场：matches.ics。
- Mac 日历 > 文件 > 新建日历订阅 > 输入 HTTPS 地址 > 位置选 iCloud。
- Settings > Pages > Source 选择 GitHub Actions。
- Settings > Secrets and variables > Actions > Secrets：RAPIDAPI_KEY；请勿公开或打印密钥。
- 单场赛程默认仅验证接口并记录数量，不公开比赛数据。确认 API 服务商允许通过公开 GitHub 仓库及 ICS 发布数据后，新建 Repository variable（Variables 标签）PUBLISH_MATCHES，值 true，才启用发布；改为 false 可暂停后续发布（不会自动删除已公开文件或历史提交）。
- Actions > Update tennis calendars > Run workflow 可手动验证/刷新。

## 更新机制
- 年度赛事每天03:17 UTC尝试更新；手动运行也会更新。
- 单场每3小时尝试更新；每次最多4次请求（ATP/WTA各最多2页，每页500），8次计划任务最多32次/天，不含手动运行。超出分页上限、接口错误均停止本次比赛更新，保留已有数据。免费套餐50次/天硬上限，以服务商实际额度为准。
- 使用已排时单打，UTC 开赛时间，未知时间不虚构。比赛名称、轮次及双方球员来自数据源。四大满贯及部分轮次中文化，其他名称按原文。
- 同比赛 ID 更新开赛时间时保持 UID，递增 SEQUENCE；保留最近7天已开赛条目，不推断赛果或结束时间。已公布赛程被移除且已获得有效新快照时，未来事件不再展示，不推断具体取消原因。
- 如果上游返回0条但已有未来比赛，则保留原日历，避免误清空；旧快照可能暂时过期，请以赛事官方安排为准。
- 更新失败时另一数据源仍可独立更新，工作流部署最后可用文件后显示错误供排查。
- GitHub 定时任务及苹果客户端刷新都可能延迟。现已验证 Mac 四大满贯订阅和 API 鉴权；真实的非空比赛数据、延期及 iPhone 同步仍需实际验证。

## 单场比赛筛选与提醒 / Match filters and alerts
- `matches.ics` 保留所有已排时的受支持单打，不额外发提醒。
- `matches-personal.ics` 根据仓库根目录 `match-preferences.json` 组合筛选。不同字段为 AND，同字段多项为 OR，球员匹配任意一方，空列表代表不限。默认不限球员，四大满贯及 ATP/WTA 1000，仅半决赛及决赛，提前 1440 与 30 分钟提醒。
- `matches-finals.ics` 为不限球员、级别的半决赛及决赛，共享提醒配置。
- `matches-level-slam.ics`、`matches-level-1000.ics`、`matches-level-500.ics`、`matches-level-250.ics`、`matches-level-finals.ics`、`matches-level-main.ics` 为对应级别的完整单场比赛，无额外提醒。级别未能确认时不会猜测为 ATP/WTA 250 或 500；优先 API rank/tier，其次匹配年度赛事日期和名称，不额外请求 API。
- 订阅网页可编辑、复制个人配置，提交至 GitHub 配置文件并运行工作流后生效；单纯在网页选项中修改并未保存。避免同时订阅重叠日历。
- 通过 ICS VALARM 发送相对开赛时间的提醒，客户端必须允许订阅日历通知。赛程临时公布或更新可能导致提前一天的提醒无法送达，不能保证实时。首次发布空日历也是正常状态。
- 配置与筛选结果采用已有 `PUBLISH_MATCHES` 开关，仅在发布启用时生成；须有供应商公开发布许可。

## 男子与女子分别订阅 / Separate ATP and WTA
- 男子：`matches-atp.ics`（全部），`matches-atp-personal.ics`（个人关注），`matches-atp-finals.ics`（半决赛和决赛）。
- 女子：`matches-wta.ics`、`matches-wta-personal.ics`、`matches-wta-finals.ics`。
- 分级订阅：`matches-atp-level-{slam|1000|500|250|finals|main}.ics`，女子同理替换 atp 为 wta。以原始数据集 UID 前缀筛选，不从赛事或球员名字推测性别。
- 原综合订阅地址仍兼容。在 `match-preferences.json` 中可选添加独立 `atp`、`wta` 对象，结构与原四个偏好字段一致；缺省时继承原综合设置。网页提供男女配置切换，复制时保存两组设置，需提交 GitHub 并运行更新才生效。
- 分组、分级和提醒均使用现有赛程数据，不增加 API 调用量。避免同时订阅同组重叠日历。
