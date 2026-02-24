from sqlmodel import Session
from ..db import engine
from ..models import WorkOrder, WorkOrderOperation, OpStatus, WorkOrderStatus
from .audit import log
from ..models import AuditAction
from datetime import datetime


def get_workorder(wo_id: int):
    with Session(engine) as session:
        return session.get(WorkOrder, wo_id)


def list_workorders():
    with Session(engine) as session:
        return session.exec(WorkOrder.select()).all()


def start_operation(op_id: int, user_id: int):
    with Session(engine) as SessionLocal:
        pass


def set_operation_status(op_id: int, status: OpStatus, produced: float = 0, scrap: float = 0, user_id: int = None):
    with Session(engine) as session:
        op = session.get(WorkOrderOperation, op_id)
        if not op:
            return None
        before = op.dict()
        op.status = status
        if status == OpStatus.IN_PROGRESS:
            op.started_at = datetime.utcnow()
        if status == OpStatus.DONE:
            op.ended_at = datetime.utcnow()
            op.produced_qty = produced
            op.scrap_qty = scrap
        session.add(op)
        session.commit()
        # update parent WO
        wo = session.get(WorkOrder, op.workorder_id)
        # agg
        last_ops = session.exec(
            WorkOrderOperation.select().where(WorkOrderOperation.workorder_id == wo.id).order_by(WorkOrderOperation.seq)
        ).all()
        wo.qty_scrap = sum(o.scrap_qty for o in last_ops)
        wo.qty_completed = last_ops[-1].produced_qty if last_ops else 0
        # status
        if any(o.status == OpStatus.IN_PROGRESS for o in last_ops):
            wo.status = WorkOrderStatus.IN_PROGRESS
            if not wo.started_at:
                wo.started_at = datetime.utcnow()
        elif all(o.status == OpStatus.DONE for o in last_ops):
            wo.status = WorkOrderStatus.DONE
            wo.finished_at = datetime.utcnow()
        session.add(wo)
        session.commit()
        log(user_id, AuditAction.STATUS_CHANGE, "WorkOrderOperation", op.id, before=before, after=op.dict())
        return op
