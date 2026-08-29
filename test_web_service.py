import io
import sys
from pathlib import Path
from fastapi.testclient import TestClient

from web_service.app import app

client = TestClient(app)

def run_tests():
    print("Testing GET / ...")
    res = client.get("/")
    assert res.status_code == 200, f"Expected 200, got {res.status_code}"
    assert "MarkItDown Web Service" in res.text, "Index page title not found"
    print("[OK] UI serving OK")

    print("Testing GET /api/health ...")
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json().get("status") == "ok"
    print("[OK] Health check OK")

    # Test conversion with test file if available
    test_files_dir = Path("packages/markitdown/tests/test_files")
    
    # 1. Plain text / markdown file
    test_json = test_files_dir / "test.json"
    if test_json.exists():
        print(f"Testing POST /api/convert with {test_json.name} ...")
        with open(test_json, "rb") as f:
            res = client.post(
                "/api/convert",
                files={"file": (test_json.name, f, "application/json")},
            )
        assert res.status_code == 200, f"Failed: {res.text}"
        data = res.json()
        assert data["status"] == "success"
        assert len(data["markdown"]) > 0
        print(f"[OK] JSON conversion OK (length: {len(data['markdown'])} chars)")

    # 2. PDF file
    test_pdf = test_files_dir / "movie-theater-booking-2024.pdf"
    if test_pdf.exists():
        print(f"Testing POST /api/convert with {test_pdf.name} ...")
        with open(test_pdf, "rb") as f:
            res = client.post(
                "/api/convert",
                files={"file": (test_pdf.name, f, "application/pdf")},
            )
        assert res.status_code == 200, f"Failed: {res.text}"
        data = res.json()
        assert data["status"] == "success"
        assert len(data["markdown"]) > 0
        print(f"[OK] PDF conversion OK (length: {len(data['markdown'])} chars)")

    print("\nALL BACKEND TESTS PASSED SUCCESSFULLY!")

if __name__ == "__main__":
    run_tests()
