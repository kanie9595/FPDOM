from sqlmodel import Session
from ..db import engine
from ..models import WorkOrderOperation


def report_qty(op_id: int, produced: float, scrap: float):
    with Session(engine) as session:
        op = session.get(WorkOrderOperation, op_id)
        if not op:
            return None
        op.produced_qty = produced
        op.scrap_qty = scrap
        session.add(op)
        session.commit()
        return op
