from sqlmodel import Session
from ..db import engine
from ..models import QualityCheck, WorkOrderOperation, QualityResult
from .audit import log
from ..models import AuditAction


def create_quality_check(operation_id: int, inspector_id: int, result: QualityResult, notes: str = None):
    with Session(engine) as session:
        qc = QualityCheck(operation_id=operation_id, inspector_id=inspector_id, result=result, notes=notes)
        session.add(qc)
        session.commit()
        # if PASS and op requires qc, allow closing
        op = session.get(WorkOrderOperation, operation_id)
        log(inspector_id, AuditAction.CREATE, "QualityCheck", qc.id, after=qc.dict())
        return qc
