from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from jinja2 import Environment, FileSystemLoader
from ..db import engine
from sqlmodel import Session, select
from ..models import Order, WorkOrder

router = APIRouter()
env = Environment(loader=FileSystemLoader("app/web/templates"))

@router.get('/login', response_class=HTMLResponse)
def login_page(request: Request):
    tmpl = env.get_template('login.html')
    return HTMLResponse(tmpl.render(request=request))

@router.post('/login')
async def login_action(request: Request, username: str = Form(...), password: str = Form(...)):
    # forward to API
    from starlette.testclient import TestClient
    from ..main import app
    client = TestClient(app)
    resp = client.post('/api/auth/login', data={'username': username, 'password': password})
    if resp.status_code == 200:
        request.session['user_id'] = resp.json()['id']
        return RedirectResponse(url='/', status_code=302)
    tmpl = env.get_template('login.html')
    return HTMLResponse(tmpl.render(error='Неверный логин', request=request))

@router.get('/dashboard', response_class=HTMLResponse)
def dashboard(request: Request):
    tmpl = env.get_template('dashboard.html')
    with Session(engine) as session:
        wips = session.exec(select(WorkOrder).where(WorkOrder.status == 'IN_PROGRESS').limit(5)).all()
    return HTMLResponse(tmpl.render(request=request, wips=wips))

@router.get('/orders', response_class=HTMLResponse)
def orders_list(request: Request):
    tmpl = env.get_template('orders_list.html')
    with Session(engine) as session:
        orders = session.exec(select(Order).order_by(Order.date_order.desc())).all()
    return HTMLResponse(tmpl.render(request=request, orders=orders))

@router.get('/orders/{order_id}', response_class=HTMLResponse)
def order_detail(request: Request, order_id: int):
    tmpl = env.get_template('order_detail.html')
    with Session(engine) as session:
        o = session.get(Order, order_id)
    return HTMLResponse(tmpl.render(request=request, order=o))

@router.post('/orders/{order_id}/release')
def order_release(request: Request, order_id: int):
    # call API
    from starlette.testclient import TestClient
    from ..main import app
    client = TestClient(app)
    client.post(f'/api/orders/{order_id}/release')
    return RedirectResponse(url=f'/orders/{order_id}', status_code=302)

@router.get('/workorders', response_class=HTMLResponse)
def workorders_list(request: Request):
    tmpl = env.get_template('workorders_list.html')
    with Session(engine) as session:
        wos = session.exec(select(WorkOrder).order_by(WorkOrder.created_at.desc())).all()
    return HTMLResponse(tmpl.render(request=request, wos=wos))

@router.get('/workorders/{wo_id}', response_class=HTMLResponse)
def workorder_detail(request: Request, wo_id: int):
    tmpl = env.get_template('workorder_detail.html')
    with Session(engine) as session:
        wo = session.get(WorkOrder, wo_id)
    return HTMLResponse(tmpl.render(request=request, wo=wo))

@router.get('/reports', response_class=HTMLResponse)
def reports(request: Request):
    tmpl = env.get_template('reports.html')
    return HTMLResponse(tmpl.render(request=request))
