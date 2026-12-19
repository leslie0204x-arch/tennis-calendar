# 网球赛事日历 V0.1
个人自用的 ICS 自动订阅服务。赛事数据依赖 TennisData 公共日历（https://tennisdata.io/calendar）；单场比赛可选接入 RapidAPI Tennis API（https://docs.tennis-api.com/fixtures）。请先核实数据源许可是否允许重新发布；如不允许，直接订阅原始链接，不要部署镜像。

## 部署
1. 在 GitHub 创建仓库，将本目录全部文件上传（包括隐藏的 .github 目录）。
2. Settings > Pages > Source 选择 GitHub Actions。
3. Settings > Actions > General 确认工作流可运行；如需比赛时间，在 Secrets and variables > Actions 添加 RAPIDAPI_KEY（自行申请并确认额度及许可）。
4. Actions > Update tennis calendars > Run workflow。成功后打开 Pages 地址，选择订阅。工作流每日运行一次；需要更快比赛更新时，先核实 API 配额，再修改 cron。
5. Mac 日历 > 文件 > 新建日历订阅 > 粘贴 HTTPS 地址 > 位置选择 iCloud。选择刷新频率。iPhone 使用同一 Apple 账户并启用 iCloud 日历。

## 限制
- 未配置 API 时不生成 matches.ics；赛事级事件来自上游，无法预测单场时间。
- 单场比赛仅覆盖 API 返回的已排时单打；未知开赛时间跳过；不虚构结束时间。该版本仅保留当前上游比赛清单，不保留历史赛果。
- 中文转换目前仅覆盖四大满贯名称，其余保留原文。赛事级 UID 保持上游原值；比赛 UID 使用 API ID。
- 上游请求失败时工作流失败，已发布页面保留上次成功版本。GitHub 定时任务可能延迟或因长期无活动被停用；苹果刷新也可能延迟。
- 本环境无法联网执行端到端测试，需部署后验证上游响应、权限、配额及苹果客户端兼容性。
