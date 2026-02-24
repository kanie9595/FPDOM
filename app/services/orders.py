from sqlmodel import Session, select
from ..db import engine
from ..models import Order, OrderLine, Product, Route, OperationTemplate, WorkOrder
from datetime import datetime
from .audit import log
from ..models import AuditAction


def create_order(number: str, customer: str, lines: list, user_id: int):
    with Session(engine) as session:
        order = Order(number=number, customer=customer)
        session.add(order)
        session.commit()
        for l in lines:
            product = session.get(Product, l["product_id"]) if isinstance(l.get("product_id"), int) else None
            line = OrderLine(order_id=order.id, product_id=l["product_id"], qty=l.get("qty", 0))
            session.add(line)
        session.commit()
        log(user_id, AuditAction.CREATE, "Order", order.id, before=None, after=order.dict())
        return order


def get_order(order_id: int):
    with Session(engine) as session:
        return session.get(Order, order_id)


def list_orders():
    with Session(engine) as session:
        return session.exec(select(Order).order_by(Order.date_order.desc())).all()


def release_order_to_production(order_id: int, user_id: int):
    """Create WorkOrders for each order line"""
    created = []
    with Session(engine) as session:
        order = session.get(Order, order_id)
        if not order:
            return []
        for line in order.lines:
            # create workorder
            w = WorkOrder(
                number=f"WO-{order.number}-{line.id}",
                order_id=order.id,
                product_id=line.product_id,
                qty_planned=line.qty,
                status="PLANNED",
            )
            session.add(w)
            session.commit()
            # copy operations
            route = session.exec(select(Route).where(Route.product_id == line.product_id)).first()
            if route:
                ops = session.exec(select(OperationTemplate).where(OperationTemplate.route_id == route.id).order_by(OperationTemplate.seq)).all()
                for op in ops:
                    from ..models import WorkOrderOperation

                    wop = WorkOrderOperation(
                        workorder_id=w.id,
                        seq=op.seq,
                        name=op.name,
                        workstation=op.workstation,
                        requires_qc=op.requires_qc,
                    )
                    session.add(wop)
            session.commit()
            created.append(w)
        log(user_id, AuditAction.CREATE, "WorkOrder", None, before=None, after={"order": order.id})
        return created
