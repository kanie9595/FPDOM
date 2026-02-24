from sqlmodel import Session
from ..db import engine
from ..models import AuditLog, AuditAction
import json

def log(user_id, action: AuditAction, entity_type=None, entity_id=None, before=None, after=None, ip=None):
    with Session(engine) as session:
        entry = AuditLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            before_json=json.dumps(before) if before is not None else None,
            after_json=json.dumps(after) if after is not None else None,
            ip=ip,
        )
        session.add(entry)
        session.commit()
        return entry
