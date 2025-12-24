from fastapi import FastAPI
import feedparser
from urllib.parse import quote
from openai import OpenAI
import os

app = FastAPI()

# OpenAI 클라이언트 (나중에 서버 환경변수에서 가져올 예정)
def get_client():
    return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

@app.get("/")
def read_root():
    return {"status": "News API is running"}

@app.get("/analyze")
def analyze_news(keyword: str):
    # 1. 뉴스 수집
    encoded_keyword = quote(keyword)
    rss_url = f"https://news.google.com/rss/search?q={encoded_keyword}&hl=ko&gl=KR&ceid=KR:ko"
    feed = feedparser.parse(rss_url)
    titles = [entry.title for entry in feed.entries[:5]]
    
    if not titles:
        return {"error": "뉴스를 찾을 수 없습니다."}

    # 2. AI 분석
    news_context = "\n".join(titles)
    client = get_client()
    prompt = f"다음 뉴스 제목들을 보고 '{keyword}' 시장의 트렌드를 요약하고 감성 점수(-1~1)를 매겨줘:\n{news_context}"
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}]
    )
    
    return {
        "keyword": keyword,
        "analysis": response.choices[0].message.content,
        "source_news": titles
    }