import os, json, re, datetime, random, pathlib
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DEEPSEEK_API_KEY"],
    base_url="https://api.deepseek.com",
)

OUT_DIR = pathlib.Path("src/content/blog")
OUT_DIR.mkdir(parents=True, exist_ok=True)

TOPICS = [
    "人工智能行业最新进展", "大模型技术突破", "AI在医疗中的应用",
    "AI芯片与算力", "开源模型生态", "AI监管与政策", "AI创业融资"
]

PROMPT_TMPL = """你是科技新闻编辑。请围绕主题「{topic}」写一篇中文新闻稿。
要求：
1. 基于公开常识和行业趋势，不编造具体人物言论和精确数字
2. 结构：标题、导语、正文3-4段、结语
3. 客观中立，不涉及政治敏感、医疗建议、投资建议
4. 输出严格JSON，字段：title, description, body（正文用\\n\\n分段），tags（数组）
只输出JSON，不要markdown代码块。"""

def call_deepseek(prompt):
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": "你是严谨的中文科技新闻编辑，只输出JSON。"},
            {"role": "user", "content": prompt},
        ],
        temperature=0.8,
        response_format={"type": "json_object"},  # DeepSeek 支持 JSON 模式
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
