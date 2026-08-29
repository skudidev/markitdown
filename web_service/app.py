import io
import os
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from markitdown import MarkItDown, StreamInfo

app = FastAPI(
    title="MarkItDown Web Service",
    description="Network-accessible document conversion service powered by MarkItDown",
    version="1.0.0",
)

# Enable CORS for all origins so LAN devices can interact seamlessly
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
STATIC_DIR.mkdir(parents=True, exist_ok=True)

# Initialize MarkItDown engine
md_engine = MarkItDown(enable_plugins=False)


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "MarkItDown Web Service"}


@app.post("/api/convert")
async def convert_file(
    file: UploadFile = File(...),
):
    """
    Accepts an uploaded file from the browser, converts it to Markdown in memory,
    and returns the converted Markdown content.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded or missing filename.")

    try:
        content = await file.read()
        file_stream = io.BytesIO(content)

        _, extension = os.path.splitext(file.filename)
        stream_info = StreamInfo(
            filename=file.filename,
            extension=extension.lower() if extension else None,
            mimetype=file.content_type,
        )

        result = md_engine.convert_stream(file_stream, stream_info=stream_info)

        markdown_text = result.markdown or ""
        title = result.title or Path(file.filename).stem

        return JSONResponse(
            content={
                "status": "success",
                "filename": file.filename,
                "title": title,
                "markdown": markdown_text,
                "size_bytes": len(content),
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "status": "error",
                "filename": file.filename,
                "detail": str(e),
            },
        )


# Mount static directory for JS / CSS if any
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
async def root():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "MarkItDown API is running. UI not found in static folder."}
