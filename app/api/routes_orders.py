from fastapi import APIRouter, Request, Form
from fastapi.responses import JSONResponse
from sqlmodel import Session, select
from ..db import engine
from ..models import Order, OrderLine
from ..services.orders import create_order, list_orders, get_order, release_order_to_production

router = APIRouter()

@router.get('/')
def api_list_orders():
    return [o.dict() for o in list_orders()]

@router.post('/')
async def api_create_order(request: Request, number: str = Form(...), customer: str = Form('')):
    user_id = request.session.get('user_id')
    # minimal: no lines via form; create empty order
    ord = create_order(number=number, customer=customer, lines=[], user_id=user_id or 0)
    return ord.dict()

@router.get('/{order_id}')
def api_get_order(order_id: int):
    o = get_order(order_id)
    if not o:
        return JSONResponse({'error': 'not found'}, status_code=404)
    return o.dict()

@router.post('/{order_id}/release')
def api_release(order_id: int, request: Request):
    user_id = request.session.get('user_id')
    created = release_order_to_production(order_id, user_id or 0)
    return {'created': [c.dict() for c in created]}
