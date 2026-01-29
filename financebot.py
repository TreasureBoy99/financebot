# 福生无量天尊
from openai import OpenAI
import feedparser
import requests
from newspaper import Article
from datetime import datetime
import time
import pytz
import os
import yaml
from dotenv import load_dotenv
import google.generativeai as genai

# 加载环境变量
load_dotenv()

# 从 config.yaml 加载配置
def load_config():
    try:
        with open("config.yaml", "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
        return config
    except Exception as e:
        print(f"❌ 加载 config.yaml 失败: {e}")
        return {}

config = load_config()

# 获取环境变量，优先级：环境变量 > 配置文件 > 默认值
ai_service = os.getenv("AI_SERVICE", config.get("ai", {}).get("provider", "openai"))  # 默认使用 openai
openai_api_key = os.getenv("OPENAI_API_KEY")
openai_base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
gemini_api_key = os.getenv("GEMINI_API_KEY")
discord_webhook_url = os.getenv("DISCORD_WEBHOOK_URL")

# 验证必要的环境变量
if not discord_webhook_url:
    raise ValueError("环境变量 DISCORD_WEBHOOK_URL 未设置，请在Github Actions中设置此变量！")

if ai_service == "openai" and not openai_api_key:
    raise ValueError("环境变量 OPENAI_API_KEY 未设置，请在Github Actions中设置此变量！")
elif ai_service == "gemini" and not gemini_api_key:
    raise ValueError("环境变量 GEMINI_API_KEY 未设置，请在Github Actions中设置此变量！")

# 初始化 AI 客户端
if ai_service == "openai":
    ai_client = OpenAI(api_key=openai_api_key, base_url=openai_base_url)
elif ai_service == "gemini":
    genai.configure(api_key=gemini_api_key)
    ai_client = genai.GenerativeModel("gemini-1.5-flash")

# 从配置中加载 RSS 源配置
def load_rss_feeds():
    try:
        return config.get("rss_feeds", {})
    except Exception as e:
        print(f"❌ 加载 RSS 源配置失败: {e}")
        return {}

# 获取北京时间
def today_date():
    return datetime.now(pytz.timezone("Asia/Shanghai")).date()

# 爬取网页正文 (用于 AI 分析，但不展示)
def fetch_article_text(url):
    try:
        print(f"📰 正在爬取文章内容: {url}")
        article = Article(url)
        article.download()
        article.parse()
        text = article.text[:1500]  # 限制长度，防止超出 API 输入限制
        if not text:
            print(f"⚠️ 文章内容为空: {url}")
        return text
    except Exception as e:
        print(f"❌ 文章爬取失败: {url}，错误: {e}")
        return "（未能获取文章正文）"

# 添加 User-Agent 头
def fetch_feed_with_headers(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    return feedparser.parse(url, request_headers=headers)


# 自动重试获取 RSS
def fetch_feed_with_retry(url, retries=3, delay=5):
    for i in range(retries):
        try:
            feed = fetch_feed_with_headers(url)
            if feed and hasattr(feed, 'entries') and len(feed.entries) > 0:
                return feed
        except Exception as e:
            print(f"⚠️ 第 {i+1} 次请求 {url} 失败: {e}")
            time.sleep(delay)
    print(f"❌ 跳过 {url}, 尝试 {retries} 次后仍失败。")
    return None

# 获取RSS内容（爬取正文但不展示）
def fetch_rss_articles(rss_feeds, max_articles=10):
    news_data = {}
    analysis_text = ""  # 用于AI分析的正文内容

    for category, sources in rss_feeds.items():
        category_content = ""
        for source, url in sources.items():
            print(f"📡 正在获取 {source} 的 RSS 源: {url}")
            feed = fetch_feed_with_retry(url)
            if not feed:
                print(f"⚠️ 无法获取 {source} 的 RSS 数据")
                continue
            print(f"✅ {source} RSS 获取成功，共 {len(feed.entries)} 条新闻")

            articles = []  # 每个source都需要重新初始化列表
            for entry in feed.entries[:5]:
                title = entry.get('title', '无标题')
                link = entry.get('link', '') or entry.get('guid', '')
                if not link:
                    print(f"⚠️ {source} 的新闻 '{title}' 没有链接，跳过")
                    continue

                # 爬取正文用于分析（不展示）
                article_text = fetch_article_text(link)
                analysis_text += f"【{title}】\n{article_text}\n\n"

                print(f"🔹 {source} - {title} 获取成功")
                articles.append(f"- [{title}]({link})")

            if articles:
                category_content += f"### {source}\n" + "\n".join(articles) + "\n\n"

        news_data[category] = category_content

    return news_data, analysis_text

# AI 生成内容摘要（基于爬取的正文）
def summarize(text):
    system_prompt = """
    你是一名专业的财经新闻分析师，请根据以下新闻内容，按照以下步骤完成任务：
    1. 提取新闻中涉及的主要行业和主题，找出近1天涨幅最高的3个行业或主题，以及近3天涨幅较高且此前2周表现平淡的3个行业/主题。（如新闻未提供具体涨幅，请结合描述和市场情绪推测热点）
    2. 针对每个热点，输出：
       - 催化剂：分析近期上涨的可能原因（政策、数据、事件、情绪等）。
       - 复盘：梳理过去3个月该行业/主题的核心逻辑、关键动态与阶段性走势。
       - 展望：判断该热点是短期炒作还是有持续行情潜力。
    3. 将以上分析整合为一篇1500字以内的财经热点摘要，逻辑清晰、重点突出，适合专业投资者阅读。
    """

    if ai_service == "openai":
        completion = ai_client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ]
        )
        return completion.choices[0].message.content.strip()
    elif ai_service == "gemini":
        response = ai_client.generate_content([system_prompt, text])
        return response.text.strip()

# 发送 Discord 推送
def send_to_discord(title, content):
    data = {
        "content": f"**{title}**",
        "embeds": [
            {
                "description": content,
                "color": 0x00ff00
            }
        ]
    }
    response = requests.post(discord_webhook_url, json=data, timeout=10)
    if response.ok:
        print("✅ Discord 推送成功")
    else:
        print(f"❌ Discord 推送失败: {response.text}")


if __name__ == "__main__":
    today_str = today_date().strftime("%Y-%m-%d")

    # 加载 RSS 源配置
    rss_feeds = load_rss_feeds()
    if not rss_feeds:
        print("❌ 没有加载到 RSS 源配置，程序退出")
        exit(1)

    # 每个网站获取最多 5 篇文章
    articles_data, analysis_text = fetch_rss_articles(rss_feeds, max_articles=5)
    
    # AI生成摘要
    summary = summarize(analysis_text)

    # 生成仅展示标题和链接的最终消息
    final_summary = f"📅 **{today_str} 财经新闻摘要**\n\n✍️ **今日分析总结：**\n{summary}\n\n---\n\n"
    for category, content in articles_data.items():
        if content.strip():
            final_summary += f"## {category}\n{content}\n\n"

    # 推送到 Discord
    send_to_discord(title=f"📌 {today_str} 财经新闻摘要", content=final_summary)
