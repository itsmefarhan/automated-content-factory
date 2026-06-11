import os
import json
import requests
import feedparser
from typing import TypedDict, List, Dict
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, END
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

if not os.getenv("GROQ_API_KEY"):
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")

# 1. Define the Shared State
class AgentState(TypedDict):
    topic: str
    raw_research: List[Dict[str, str]]
    newsletter_draft: str
    social_media_assets: Dict[str, str]

# Initialize Groq LLM
llm = ChatGroq(model_name="llama-3.3-70b-versatile", temperature=0.3)

# 2. Pure Python RSS & Tavily REST API Functions
def fetch_rss_trends(topic: str) -> List[Dict[str, str]]:
    """Parses standard tech RSS feeds and filters for relevant topics."""
    # Example curated list of tech feeds
    rss_feeds = [
        "https://news.ycombinator.com/rss",
        "https://techcrunch.com/feed/",
        "https://theverge.com/rss/index.xml"
    ]
    
    matched_articles = []
    
    for url in rss_feeds:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:15]: # Look at top 15 from each
                title = entry.get("title", "")
                summary = entry.get("summary", "")
                link = entry.get("link", "")
                
                # Simple keyword matching to see if it aligns with the user's topic
                if topic.lower() in title.lower() or topic.lower() in summary.lower():
                    matched_articles.append({
                        "title": title,
                        "url": link,
                        "content": summary[:500] # Grab a snippet for context
                    })
        except Exception as e:
            print(f"Error parsing RSS feed {url}: {e}")
            
    return matched_articles

def fetch_tavily_rest_api(query: str) -> List[Dict[str, str]]:
    """Calls the Tavily Search REST API directly using standard HTTP requests."""
    api_key = os.environ.get("TAVILY_API_KEY")
    if not api_key:
        print("Tavily API key missing. Skipping web search.")
        return []

    url = "https://api.tavily.com/search"
    headers = {"Content-Type": "application/json"}
    payload = {
        "api_key": api_key,
        "query": query,
        "search_depth": "basic",
        "max_results": 5
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()
        
        results = []
        for res in data.get("results", []):
            results.append({
                "title": res.get("title"),
                "url": res.get("url"),
                "content": res.get("content")
            })
        return results
    except Exception as e:
        print(f"Tavily REST API call failed: {e}")
        return []

# 3. Refactored Agent A (The Hybrid Trend Hunter)
def trend_hunter_agent(state: AgentState) -> Dict:
    """
    Agent A: Tries gathering curated data from RSS feeds first. 
    If results are insufficient, it falls back to Tavily's REST API.
    """
    topic = state["topic"]
    print(f"Scanning RSS feeds for: {topic}...")
    research = fetch_rss_trends(topic)
    
    # Fallback/Expansion: If RSS feeds didn't yield enough dense info, query the live web
    if len(research) < 3:
        print("Curated RSS pools low. Invoking Tavily REST API for wider net...")
        search_query = f"latest trending developments breakthroughs news in {topic}"
        web_results = fetch_tavily_rest_api(search_query)
        research.extend(web_results)
        
    # Deduplicate or truncate if necessary
    return {"raw_research": research[:6]}

# 4. Agent B: The Editor
def editor_agent(state: AgentState) -> Dict:
    research_context = "\n\n".join([
        f"Title: {a['title']}\nURL: {a['url']}\nContent: {a['content']}" 
        for a in state['raw_research']
    ])
    
    prompt = f"""
    You are an expert tech editor. Synthesize the following raw research into an engaging, structured weekly newsletter summary about {state['topic']}.
    
    Requirements:
    - Include an attention-grabbing headline.
    - Write a brief introductory hook.
    - Break down the main trends into 3 distinct, valuable sections.
    - Keep the tone professional yet highly engaging.

    Raw Research:
    {research_context}
    """
    response = llm.invoke(prompt)
    return {"newsletter_draft": response.content}

# 5. Agent C: The Social Media Manager
class SocialAssets(BaseModel):
    short_video_script: str = Field(description="A 60-second engaging hook and script for TikTok/Reels.")
    thread: str = Field(description="A concise 3-5 tweet X/Twitter thread breaking down the core takeaway.")
    catchy_post: str = Field(description="A punchy LinkedIn post focused on professional value.")

def social_media_manager_agent(state: AgentState) -> Dict:
    structured_llm = llm.with_structured_output(SocialAssets)
    
    prompt = f"""
    You are a world-class Social Media Manager. Take the following newsletter draft and repurpose it into three specific formats:
    1. A short-form video script (TikTok/Reels format with visual cues).
    2. A Twitter/X thread (3-5 highly engaging tweets).
    3. A professional LinkedIn post.

    Newsletter Draft:
    {state['newsletter_draft']}
    """
    assets = structured_llm.invoke(prompt)
    return {
        "social_media_assets": {
            "video_script": assets.short_video_script,
            "twitter_thread": assets.thread,
            "linkedin_post": assets.catchy_post
        }
    }

# 6. Graph Construction
workflow = StateGraph(AgentState)

workflow.add_node("trend_hunter", trend_hunter_agent)
workflow.add_node("editor", editor_agent)
workflow.add_node("social_media_manager", social_media_manager_agent)

workflow.set_entry_point("trend_hunter")
workflow.add_edge("trend_hunter", "editor")
workflow.add_edge("editor", "social_media_manager")
workflow.add_edge("social_media_manager", END)

content_factory_app = workflow.compile()