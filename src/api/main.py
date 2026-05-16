"""
FastAPI main service configuration for paperless-qc
"""
import sys
import os

# Add src to path for absolute imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import uuid
from datetime import datetime
import asyncio
import os

from preprocessor import preprocess_for_ocr, convert_to_grayscale, binarize_image, denoise_image
from ocr_engine import OCREngine
from quality_scorer import QualityScorer
from rule_engine import RuleEngine
from reporter import export_to_csv
from render_html import render_html_report

# Resolve static path relative to project root
STATIC_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'static')


# Task status enum
class TaskStatus:
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


# In-memory task storage (for demo purposes)
tasks = {}


class UploadResponse(BaseModel):
    task_id: str
    message: str


class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    created_at: str
    result: Optional[dict] = None


class ReportResponse(BaseModel):
    task_id: str
    report: dict


app = FastAPI(
    title="Paperless-QC API",
    description="病历归档质检API服务",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"message": "Paperless-QC API Server", "version": "1.0.0"}


@app.get("/health")
def health_check():
    """Health check endpoint"""
    # Create OCR engine to check availability
    ocr = OCREngine(use_mock=True)
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "ocr": "mock mode" if ocr.use_mock else "available"
        }
    }


@app.post("/api/upload", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a PDF file for quality control inspection.
    Returns a task ID for tracking the inspection progress.
    """
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    # Validate file size (max 50MB)
    content = await file.read()
    if len(content) > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File size exceeds 50MB limit")

    # Create task
    task_id = str(uuid.uuid4())
    tasks[task_id] = {
        "status": TaskStatus.PENDING,
        "filename": file.filename,
        "created_at": datetime.now().isoformat(),
        "result": None,
        "error": None
    }

    # Start background processing
    asyncio.create_task(process_file(task_id, content, file.filename))

    return UploadResponse(
        task_id=task_id,
        message="File uploaded successfully. Use the task_id to check status."
    )


async def process_file(task_id: str, content: bytes, filename: str):
    """Background task to process the uploaded file"""
    try:
        tasks[task_id]["status"] = TaskStatus.PROCESSING

        # For demo purposes, we'll simulate processing with mock data
        # In production, this would actually process the PDF
        await asyncio.sleep(1)  # Simulate processing time

        # Mock result
        mock_result = {
            "record_id": f"<EXAMPLE_RECORD_ID>",
            "total_pages": 45,
            "quality_score": 62,
            "issues": [
                {"page": 12, "type": "blur", "description": "页面模糊"},
                {"page": 13, "type": "blur", "description": "页面模糊"},
                {"page": 14, "type": "blur", "description": "页面模糊"},
                {"page": 15, "type": "blur", "description": "页面模糊"},
                {"page": 23, "type": "missing", "description": "疑似缺页"}
            ],
            "timestamps": {
                "admission": "2025-01-15 08:30:00",
                "discharge": "2025-01-22 10:00:00"
            }
        }

        tasks[task_id]["status"] = TaskStatus.COMPLETED
        tasks[task_id]["result"] = mock_result

    except Exception as e:
        tasks[task_id]["status"] = TaskStatus.FAILED
        tasks[task_id]["error"] = str(e)


@app.get("/api/status/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    """Query the status of a quality control task"""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    task = tasks[task_id]
    return TaskStatusResponse(
        task_id=task_id,
        status=task["status"],
        created_at=task["created_at"],
        result=task.get("result")
    )


@app.get("/api/reports")
async def list_reports():
    """List all tasks and their status"""
    return {
        "tasks": [
            {
                "task_id": tid,
                "status": t["status"],
                "filename": t["filename"],
                "created_at": t["created_at"],
                "has_result": t.get("result") is not None
            }
            for tid, t in tasks.items()
        ]
    }


@app.get("/api/report/{task_id}")
async def get_report(task_id: str, format: str = "json"):
    """
    Get the quality control report for a completed task.
    format: 'json' or 'html'
    """
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    task = tasks[task_id]
    if task["status"] != TaskStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Task not completed yet")

    result = task["result"]

    if format == "html":
        # Generate HTML report
        html_content = render_html_report(result, output_path=None)
        return JSONResponse(content={"html": html_content})
    else:
        return JSONResponse(content={"report": result})


@app.get("/dashboard")
async def dashboard():
    """Frontend dashboard page"""
    index_path = os.path.join(STATIC_DIR, 'vue-app', 'index.html')
    with open(index_path, 'r', encoding='utf-8') as f:
        return HTMLResponse(content=f.read(), status_code=200)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)