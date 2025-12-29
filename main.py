from fastapi import FastAPI
import feedparser
from urllib.parse import quote
from openai import OpenAI
import os
import traceback

app = FastAPI()

@app.get("/")
def read_root():
    return {"status": "API is running"}

@app.get("/analyze")
def analyze_news(keyword: str):
    try:
        # 1. 환경변수 확인
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return {"error": "OPENAI_API_KEY가 Render 환경변수에 설정되지 않았습니다."}

        # 2. 뉴스 수집
        encoded_keyword = quote(keyword)
        rss_url = f"https://news.google.com/rss/search?q={encoded_keyword}&hl=ko&gl=KR&ceid=KR:ko"
        feed = feedparser.parse(rss_url)
        titles = [entry.title for entry in feed.entries[:5]]
        
        if not titles:
            return {"error": "뉴스를 수집하지 못했습니다. 키워드를 확인하세요."}

        # 3. OpenAI 호출
        client = OpenAI(api_key=api_key)
        news_context = "\n".join(titles)
        
        # 여기서 에러가 많이 납니다. 예외 처리를 위해 분리
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": f"다음 뉴스를 요약해줘: {news_context}"}]
        )
        
        return {
            "keyword": keyword,
            "analysis": response.choices[0].message.content,
            "source_news": titles
        }

    except Exception as e:
        # 에러 내용을 브라우저에 그대로 출력합니다.
        return {
            "error_message": str(e),
            "error_type": str(type(e)),
            "traceback": traceback.format_exc()
        }
