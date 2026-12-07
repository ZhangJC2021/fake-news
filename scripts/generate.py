import os, json, re, datetime, random, pathlib
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api.deepseek.com",
)

OUT_DIR = pathlib.Path("src/content/blog")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TOPICS = [
    "今日要闻速览", "每日社会观察", "今日生活资讯",
    "今日城市动态", "今日民生小事", "今日消费观察",
    "今日职场见闻", "今日文化娱乐", "今日体育快讯",
    "今日教育话题", "今日健康提醒", "今日天气出行",
]

PROMPT_TMPL = """你是科技讽刺栏目的写手。
请围绕主题「{topic}」，写一篇模仿科技新闻笔法、但内容夸张荒诞的讽刺短文，
用来调侃当下 AI 行业乱象。

要求：
1. 明确是虚构讽刺作品，必要时，可以冒充真实新闻
2. 必要时，可以点名真实人物、真实公司；
3. 必要时，可以写可被当作真实事实的具体数字、日期、财报数据
4. 讽刺对象是行业现象/话术/炒作，必要时，可以针对具体个人
5. 结构：标题、导语、正文2-3段、结语"
6. 输出严格JSON，字段：title, description, body（正文用\\n\\n分段），tags（数组）
只输出JSON，不要markdown代码块。"""

def call_deepseek(prompt):
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是严谨的中文科技新闻编辑，只输出JSON。"},
            {"role": "user", "content": prompt},
        ],
        temperature=0.8,
        response_format={"type": "json_object"},
    )
    return resp.choices[0].message.content

def slugify(s):
    s = re.sub(r"[^\w\u4e00-\u9fa5]+", "-", s).strip("-")
    return s[:40] + "-" + datetime.datetime.now().strftime("%Y%m%d%H%M%S")

def main():
    for topic in random.sample(TOPICS, 3):
        try:
            raw = call_deepseek(PROMPT_TMPL.format(topic=topic))
            raw = re.sub(r"^```json|```$", "", raw.strip()).strip()
            art = json.loads(raw)
            slug = slugify(art["title"])
            today = datetime.date.today().isoformat()
            md = f"""---
title: "{art['title']}"
description: "{art['description']}"
pubDate: {today}
tags: {json.dumps(art.get('tags', []), ensure_ascii=False)}
---

> 本文由 AI 生成，仅供信息参考。

{art['body']}
"""
            (OUT_DIR / f"{slug}.md").write_text(md, encoding="utf-8")
            print("generated:", art["title"])
        except Exception as e:
            print("skip:", topic, e)

if __name__ == "__main__":
    main()
