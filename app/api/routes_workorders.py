from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from sqlmodel import Session, select
from ..db import engine
from ..models import WorkOrder, WorkOrderOperation, OpStatus
from ..services.workorders import set_operation_status, get_workorder

router = APIRouter()

@router.get('/')
def list_wos():
    with Session(engine) as session:
        wos = session.exec(select(WorkOrder).order_by(WorkOrder.created_at.desc())).all()
        return [w.dict() for w in wos]

@router.get('/{wo_id}')
def get_wo(wo_id: int):
    wo = get_workorder(wo_id)
    if not wo:
        return JSONResponse({'error': 'not found'}, status_code=404)
    return wo.dict()

@router.post('/operation/{op_id}/start')
def start_op(op_id: int, request: Request):
    user_id = request.session.get('user_id')
    op = set_operation_status(op_id, OpStatus.IN_PROGRESS, user_id=user_id)
    return op.dict() if op else JSONResponse({'error': 'not found'}, status_code=404)

@router.post('/operation/{op_id}/done')
def done_op(op_id: int, produced: float = 0, scrap: float = 0, request: Request = None):
    user_id = request.session.get('user_id')
    op = set_operation_status(op_id, OpStatus.DONE, produced=produced, scrap=scrap, user_id=user_id)
    return op.dict() if op else JSONResponse({'error': 'not found'}, status_code=404)
