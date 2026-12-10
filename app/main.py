from contextlib import asynccontextmanager
from pathlib import Path
import re
from urllib.parse import urlparse

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from app.database import (
    create_short_link,
    delete_link,
    get_all_links,
    init_db,
    resolve_and_increment,
)
from app.qr_utils import build_qr_base64, build_qr_bytes

BASE_DIR = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))
ALIAS_PATTERN = re.compile(r"^[a-zA-Z0-9_-]{3,24}$")


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="shortqr", description="Acortador de URLs y generador de códigos QR", lifespan=lifespan)


def normalize_url(raw_url: str) -> str:
    url = raw_url.strip()
    if not url:
        raise ValueError("Debes introducir una URL.")
    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"
    parsed = urlparse(url)
    if not parsed.netloc or "." not in parsed.netloc:
        raise ValueError("La URL introducida no parece válida.")
    return url


@app.get("/", response_class=HTMLResponse)
async def home(request: Request, error: str | None = None):
    base_url = str(request.base_url).rstrip("/")
    links = get_all_links()
    for item in links:
        short_url = f"{base_url}/{item['code']}"
        item["short_url"] = short_url
        item["qr_b64"] = build_qr_base64(short_url)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"links": links, "error": error},
    )


@app.post("/shorten")
async def shorten(
    original_url: str = Form(...),
    custom_code: str = Form(""),
):
    try:
        clean_url = normalize_url(original_url)
        alias = custom_code.strip() or None
        if alias is not None and not ALIAS_PATTERN.match(alias):
            raise ValueError("El alias debe tener entre 3 y 24 caracteres (letras, números, '-' o '_').")
        create_short_link(clean_url, custom_code=alias)
    except ValueError as exc:
        return RedirectResponse(url=f"/?error={exc}", status_code=303)

    return RedirectResponse(url="/", status_code=303)


@app.post("/delete/{code}")
async def remove_link(code: str):
    delete_link(code)
    return RedirectResponse(url="/", status_code=303)


@app.get("/qr/{code}.png")
async def download_qr(code: str, request: Request):
    base_url = str(request.base_url).rstrip("/")
    short_url = f"{base_url}/{code}"
    png_bytes = build_qr_bytes(short_url)
    return Response(
        content=png_bytes,
        media_type="image/png",
        headers={"Content-Disposition": f'attachment; filename="qr-{code}.png"'},
    )


@app.get("/{code}")
async def redirect_to_target(code: str):
    target_url = resolve_and_increment(code)
    if not target_url:
        raise HTTPException(status_code=404, detail="Enlace corto no encontrado.")
    return RedirectResponse(url=target_url, status_code=307)