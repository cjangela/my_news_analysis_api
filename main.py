from fastapi import FastAPI
import feedparser
from urllib.parse import quote
from openai import OpenAI
import os

app = FastAPI()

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
    titles = [entry.title for entry in feed.entries[:7]] # 7개로 확장
    
    if not titles:
        return {"error": "뉴스를 찾을 수 없습니다."}

    # 2. AI 분석 (요청하신 양식 적용)
    news_context = "\n".join([f"- {t}" for t in titles])
    client = get_client()
    
    prompt = f"""
    당신은 전문 데이터 분석가입니다. 아래 뉴스 제목들을 읽고 다음 양식에 맞춰 리포트를 작성해 주세요.
    
    1. 시장 건강도 지수 (Market Health Index):
       - 수집된 뉴스를 종합하여 현재 시장의 분위기를 0(매우 부정)에서 100(매우 긍정) 사이의 점수로 수치화하고 이유를 설명해 주세요.

    2. 전체적인 시장 트렌드 (3줄 요약):
       - 현재 시장의 핵심 흐름을 3문장으로 요약해 주세요.

    3. 주요 뉴스별 감성 분석:
       - 각 뉴스 제목 뒤에 [긍정], [부정], [중립] 표시를 하고, 아주 짧은 이유를 적어주세요.

    4. 데이터 분석가로서의 인사이트 (한 줄):
       - 이 데이터를 바탕으로 향후 주목해야 할 지표나 변화를 한 줄로 제안해 주세요.

    분석할 뉴스 리스트:
    {news_context}
    """
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3 # 분석의 일관성을 위해 낮게 설정
    )
    
    return {
        "keyword": keyword,
        "analysis": response.choices[0].message.content,
        "source_news": titles
    }
