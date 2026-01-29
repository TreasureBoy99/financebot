# 📈 FinNewsCollectionBot · 每日财经速递

**为专业投资者打造的智能财经资讯助手**

[![📡 RSS 财经新闻自动推送](https://github.com/sgrsun3/FinNewsCollectionBot/actions/workflows/rss-bot.yml/badge.svg)](https://github.com/sgrsun3/FinNewsCollectionBot/actions/workflows/rss-bot.yml)
![GitHub Stars](https://img.shields.io/github/stars/sgrsun3/FinNewsCollectionBot?style=social)
![License](https://img.shields.io/github/license/sgrsun3/FinNewsCollectionBot)

---
## 🧧 支持作者 · 让项目持续进化！

如果本项目对你有帮助，欢迎打赏支持，资助我多喝几杯咖啡 ☕，跑更多模型 💻～

<div align="center">
  <img src="https://github.com/user-attachments/assets/0f8c1057-3ab2-4e87-8c32-5a7726214a5d" width="280" />
</div>

- 💬 微信号：`ArkhamKni9ht`
- 🙌 感谢每一位 Star、Fork 和支持者！

> ✨ 金融爸爸一块钱我不嫌少，一百块我也不嫌多 😊
---

## 🎯 项目简介

FinNewsCollectionBot 是一款为券商分析师、基金经理、研究员等专业投资人量身打造的**财经资讯智能摘要助手**。

它自动聚合主流财经媒体的 RSS 信息源，并调用 **OpenAI 或 Gemini 大语言模型**，每天两次推送核心财经摘要，帮助你快速掌握全球市场动态、产业趋势与政策走向。

---

## 🚀 核心功能

- ⏰ **每日两次自动摘要推送**  
  每天上午 09:00、下午 17:00 定时运行，生成分析报告

- 🌐 **多源财经 RSS 聚合**  
  支持华尔街见闻、36氪、东方财富、华尔街日报、BBC 等主流财经媒体

- 🧠 **大模型深度分析**  
  支持 OpenAI 和 Gemini 大语言模型，自动提炼财经新闻的核心内容与趋势判断

- 📲 **Discord 即时推送**  
  集成 Discord Webhook，生成的财经摘要自动推送至你的 Discord 频道

- ⚙️ **灵活配置**  
  RSS 源配置移至 config.yaml 文件，敏感参数通过环境变量控制

---

## 🧑‍💻 技术栈

- Python
- feedparser + newspaper3k
- OpenAI / Gemini 大语言模型 API
- pyyaml + python-dotenv
- GitHub Actions 自动定时部署

---

## 🔧 快速开始（快速部署）

1. **Fork 本项目**
2. 配置你的 RSS 源地址（在 config.yaml 文件中）
3. 在 GitHub 中设置 Secrets：
   ```bash
   # 必选配置
   DISCORD_WEBHOOK_URL=your_discord_webhook_url
   
   # AI 服务配置（二选一）
   # 方案 1: 使用 OpenAI
   OPENAI_API_KEY=your_openai_api_key
   # 可选
   # OPENAI_BASE_URL=https://api.openai.com/v1
   
   # 方案 2: 使用 Gemini
   AI_SERVICE=gemini
   GEMINI_API_KEY=your_gemini_api_key
   ```
4. 自动触发 GitHub Actions 开始运行

📌 成功部署后，每天两次财经摘要将自动生成并推送到你的 Discord 频道！

---

## 💼 使用场景

- 券商/基金公司/研究所自动生成投资快报
- 金融从业者日常资讯监测
- 个人投资者快捷了解宏观政策/产业热点
- 财经内容运营/财经公众号 AI 辅助创作

---

## 📌 示例流程图

```mermaid
graph TD
  A[财经RSS源] --> B[抓取文章]
  B --> C[调用大语言模型]
  C --> D[生成财经摘要]
  D --> E[Discord推送到频道]
```

---

## 🛠️ 后续规划

- ✅ 增加更多 RSS 财经数据源
- ✅ 引入情绪分析与金融事件检测
- ✅ 支持 OpenAI 和 Gemini 大语言模型
- ✅ 迁移到 Discord 推送
- ⏳ 支持多语言财经摘要生成
- ⏳ 构建简洁前端页面用于非技术用户管理配置

---

## 🤝 欢迎参与

📬 欢迎 Star ⭐ / Fork 🍴 / PR 💡 本项目，一起共建更智能的财经决策工具。

你也可以通过 Issues 留言建议功能，或私信我交流使用体验～

---

© 2024 sgrsun3 | MIT License
