from fastapi import APIRouter
from sqlmodel import Session, select, func
from ..db import engine
from ..models import WorkOrder, WorkOrderOperation

router = APIRouter()

@router.get('/production')
def production_report():
    with Session(engine) as session:
        # simple totals
        total_completed = session.exec(select(func.sum(WorkOrder.qty_completed))).one()[0] or 0
        total_scrap = session.exec(select(func.sum(WorkOrder.qty_scrap))).one()[0] or 0
        return {"total_completed": total_completed, "total_scrap": total_scrap}

@router.get('/top-products')
def top_products():
    with Session(engine) as session:
        rows = session.exec(select(WorkOrder.product_id, func.sum(WorkOrder.qty_completed)).group_by(WorkOrder.product_id).order_by(func.sum(WorkOrder.qty_completed).desc()).limit(5)).all()
        return {"top": rows}*** End Patch