"""
Tests for FastAPI endpoints
"""
import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'api'))

from main import app, tasks, TaskStatus


client = TestClient(app)


def test_root():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()
    assert "version" in response.json()


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data
    assert "services" in data


def test_upload_file_success():
    """Test successful file upload"""
    # Create a mock PDF content
    content = b"%PDF-1.4 mock pdf content for testing"

    response = client.post(
        "/api/upload",
        files={"file": ("test.pdf", content, "application/pdf")}
    )

    assert response.status_code == 200
    data = response.json()
    assert "task_id" in data
    assert data["message"] == "File uploaded successfully. Use the task_id to check status."


def test_upload_file_invalid_type():
    """Test upload with invalid file type"""
    content = b"not a pdf"

    response = client.post(
        "/api/upload",
        files={"file": ("test.txt", content, "text/plain")}
    )

    assert response.status_code == 400
    assert "Only PDF files are accepted" in response.json()["detail"]


def test_upload_file_too_large():
    """Test upload with file exceeding size limit"""
    # Create content larger than 50MB
    content = b"x" * (51 * 1024 * 1024)

    response = client.post(
        "/api/upload",
        files={"file": ("large.pdf", content, "application/pdf")}
    )

    assert response.status_code == 400
    assert "50MB" in response.json()["detail"]


def test_get_task_status_not_found():
    """Test getting status of non-existent task"""
    response = client.get("/api/status/nonexistent-task-id")
    assert response.status_code == 404


def test_list_reports_empty():
    """Test listing reports when no tasks exist"""
    # Clear tasks for clean test
    tasks.clear()

    response = client.get("/api/reports")
    assert response.status_code == 200
    data = response.json()
    assert "tasks" in data
    assert len(data["tasks"]) == 0


def test_get_report_not_found():
    """Test getting report for non-existent task"""
    response = client.get("/api/report/nonexistent-task-id")
    assert response.status_code == 404


def test_get_report_not_completed():
    """Test getting report for task that hasn't completed"""
    task_id = "test-task-id"
    tasks[task_id] = {
        "status": TaskStatus.PROCESSING,
        "filename": "test.pdf",
        "created_at": "2025-01-15T10:00:00",
        "result": None,
        "error": None
    }

    response = client.get(f"/api/report/{task_id}")
    assert response.status_code == 400
    assert "not completed" in response.json()["detail"]


def test_full_workflow():
    """Test complete upload -> status -> report workflow"""
    # Clear tasks
    tasks.clear()

    # Upload file
    content = b"%PDF-1.4 mock pdf content"
    upload_response = client.post(
        "/api/upload",
        files={"file": ("workflow_test.pdf", content, "application/pdf")}
    )

    assert upload_response.status_code == 200
    task_id = upload_response.json()["task_id"]

    # Check initial status
    status_response = client.get(f"/api/status/{task_id}")
    assert status_response.status_code == 200
    # Note: task might still be pending or completed by now

    # List reports
    reports_response = client.get("/api/reports")
    assert reports_response.status_code == 200
    assert len(reports_response.json()["tasks"]) >= 1