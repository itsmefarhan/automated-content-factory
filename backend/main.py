from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from graph import content_factory_app

app = FastAPI(title="Automated Content Factory Backend")

# Allow Next.js frontend to communicate smoothly
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class GenerationRequest(BaseModel):
    topic: str

@app.post("/api/generate-content")
async def generate_content(payload: GenerationRequest):
    try:
        # Initialize graph state
        initial_state = {
            "topic": payload.topic,
            "raw_research": [],
            "newsletter_draft": "",
            "social_media_assets": {}
        }
        
        # Stream or execute the graph synchronously
        final_output = await content_factory_app.ainvoke(initial_state)
        
        return {
            "status": "success",
            "topic": final_output["topic"],
            "newsletter": final_output["newsletter_draft"],
            "social_assets": final_output["social_media_assets"],
            "sources": [{"title": a["title"], "url": a["url"]} for a in final_output["raw_research"]]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))