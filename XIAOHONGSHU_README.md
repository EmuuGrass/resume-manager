# 小红书自动发布系统

## 系统概述
这是一个完整的自动小红书发布系统，每天自动生成并保存市场分析内容到小红书格式。

## 文件结构
```
/home/admin/clawd/
├── xiaohongshu_content_generator.py  # 内容生成器
├── xiaohongshu_publisher.py         # 发布器
├── send_to_xiaohongshu.py           # 一键发布脚本
├── xiaohongshu_config.json          # 配置文件
├── xiaohongshu_contents/            # 生成的内容文件
└── XIAOHONGSHU_README.md            # 本文档
```

## 功能特点

### 1. 真实数据支持
- 使用东方财富实时API获取真实市场数据
- 支持6大核心赛道分析：电网、光伏、半导体、AI、新能源汽车、有色金属
- 自动分析市场趋势和资金流向

### 2. 智能内容生成
- 自动生成小红书风格的内容（带emoji和话题标签）
- 多种内容模板随机选择
- 智能投资建议生成

### 3. 多种发布方式
- **文件方式**（默认）：生成内容文件，手动复制发布
- **API方式**：需要配置小红书官方API
- **Selenium方式**：Web自动化发布（需要账号密码）

### 4. 定时任务
已设置3个定时任务：
1. **早盘分析**：9:30（周一至周五）
2. **午间总结**：12:00（周一至周五）
3. **收盘总结**：15:00（周一至周五）

## 使用方法

### 手动测试
```bash
# 测试内容生成
python3 xiaohongshu_content_generator.py

# 测试发布（文件方式）
python3 send_to_xiaohongshu.py

# 显示发布状态
python3 xiaohongshu_publisher.py --status
```

### 查看生成的内容
```bash
# 查看最新生成的内容文件
ls -la /home/admin/clawd/xiaohongshu_contents/
cat /home/admin/clawd/xiaohongshu_contents/xiaohongshu_*.txt | head -20
```

### 手动发布到小红书
1. 打开小红书APP
2. 点击底部中间的"+"号
3. 选择"发布笔记"
4. 复制生成的内容文件中的文本
5. 添加相关图片（可选）
6. 点击发布

## 配置说明

### 配置文件：`xiaohongshu_config.json`
```json
{
  "publish_method": "file",      // 发布方式：file, api, selenium
  "use_real_data": true,         // 使用真实数据
  "save_content": true,          // 保存内容到文件
  "content_dir": "/home/admin/clawd/xiaohongshu_contents"
}
```

### 启用API发布（如果需要）
1. 申请小红书开发者账号
2. 获取API密钥
3. 修改配置文件中的`api_config`部分
4. 设置`"publish_method": "api"`

### 启用Selenium自动化发布（如果需要）
1. 安装Chrome和chromedriver
2. 配置小红书账号密码
3. 修改配置文件中的`selenium_config`部分
4. 设置`"publish_method": "selenium"`

## 定时任务详情

### 现有任务
| 任务名称 | 时间 | 频率 | 说明 |
|---------|------|------|------|
| 小红书早盘分析 | 9:30 | 周一至周五 | 开盘后分析 |
| 小红书午间总结 | 12:00 | 周一至周五 | 午间总结 |
| 小红书收盘总结 | 15:00 | 周一至周五 | 收盘总结 |
| 盘中板块排行 | 10:30, 14:30 | 周一至周五 | 飞书报告 |
| 飞书报告推送 | 16:05 | 周一至周五 | 综合报告 |

### 管理定时任务
```bash
# 查看所有任务
moltbot cron list

# 手动运行任务
moltbot cron run <job_id>

# 禁用/启用任务
moltbot cron update <job_id> '{"enabled": false}'
```

## 故障排除

### 1. 数据获取失败
- 检查网络连接
- 东方财富API可能变更，需要更新接口
- 备用方案：使用模拟数据

### 2. 内容生成失败
- 检查Python依赖：`requests`库
- 检查文件权限
- 查看日志文件

### 3. 定时任务不执行
- 检查cron服务状态：`moltbot cron status`
- 检查任务是否启用
- 查看系统时间是否正确

## 后续优化建议

### 短期优化
1. 添加更多内容模板
2. 优化话题标签选择
3. 添加图片生成功能（配合市场图表）

### 中期优化
1. 实现真正的API自动发布
2. 添加发布成功率统计
3. 支持多账号发布

### 长期优化
1. 机器学习优化内容质量
2. 用户互动分析
3. 竞品内容分析

## 注意事项

1. **数据准确性**：虽然使用真实数据，但仅供参考
2. **投资风险**：内容不构成投资建议
3. **合规性**：遵守小红书平台规则
4. **频率控制**：避免发布过于频繁

## 技术支持
如有问题，请检查：
1. 日志文件：`/home/admin/clawd/logs/`
2. 状态文件：`/home/admin/clawd/xiaohongshu_status.json`
3. 生成的内容文件：`/home/admin/clawd/xiaohongshu_contents/`

---
**系统版本**: v1.0  
**最后更新**: 2026-02-11  
**作者**: 铁子 (AI助手)