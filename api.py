from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os

from auto_agent import run_pipeline, FINAL_VIDEO_PATH

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class VideoRequest(BaseModel):
    prompt: str

@app.post("/generate-video")
def generate_video(req: VideoRequest): # <--- REMOVED 'async' HERE
    try:
        print(f"\n--- NEW API REQUEST RECEIVED: {req.prompt} ---")
        
        video_path = run_pipeline(req.prompt)
        
        if os.path.exists(video_path):
            return FileResponse(video_path, media_type="video/mp4", filename="personalized_lesson.mp4")
        else:
            raise HTTPException(status_code=500, detail="Video generated but file not found.")
            
    except Exception as e:
        print(f"Backend Error: {str(e)}") # This will print the exact error to your terminal
        raise HTTPException(status_code=500, detail=str(e))