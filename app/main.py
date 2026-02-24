from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from jinja2 import Environment, FileSystemLoader, select_autoescape
import logging
from .settings import settings
from .db import init_db, engine
from . import models
from .web.routes_pages import router as web_router
from .api.routes_auth import router as auth_api
from .api.routes_orders import router as orders_api
from .api.routes_workorders import router as workorders_api
from .api.routes_reports import router as reports_api

logger = logging.getLogger("uvicorn")

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)

# init DB
init_db()

# templates
templates_env = Environment(
    loader=FileSystemLoader("app/web/templates"),
    autoescape=select_autoescape(["html", "xml"]),
)

app.mount("/static", StaticFiles(directory="app/web/static"), name="static")

# include routers
app.include_router(web_router)
app.include_router(auth_api, prefix="/api/auth")
app.include_router(orders_api, prefix="/api/orders")
app.include_router(workorders_api, prefix="/api/workorders")
app.include_router(reports_api, prefix="/api/reports")

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return RedirectResponse(url="/dashboard")

# simple health
@app.get("/health")
def health():
    return {"status": "ok"}
