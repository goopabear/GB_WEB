from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse


router = APIRouter(tags=["Frontend"])

_MAIN_PAGE_FILE = Path(__file__).resolve().parent.parent / "frontend" / "index.html"


@router.get("/")
async def main_page() -> FileResponse:
    return FileResponse(_MAIN_PAGE_FILE, media_type="text/html")