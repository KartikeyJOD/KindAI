from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from backend import analyze_student_content

app = FastAPI(title="KindAI API")

# Allow your Chrome extension (and local tests) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Lock this down to your extension ID once published
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AnalyzeRequest(BaseModel):
    text: str
    context: Optional[str] = None

@app.get("/")
def health_check():
    return {"status": "KindAI API is live"}

@app.post("/analyze")
def analyze_endpoint(request: AnalyzeRequest):
    if not request.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty.")
    try:
        # Calls your existing function in backend.py
        result = analyze_student_content(request.text)
        return {"ok": True, "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))