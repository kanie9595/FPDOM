from typing import Optional, List
from datetime import datetime
from sqlmodel import SQLModel, Field, Relationship
import enum

class Role(str, enum.Enum):
    admin = "admin"
    planner = "planner"
    supervisor = "supervisor"
    operator = "operator"
    qc = "qc"

class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(index=True, unique=True)
    hashed_password: str
    role: Role = Role.operator

class Product(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    code: str
    name: str
    uom: str = "шт"
    active: bool = True
    route: Optional["Route"] = Relationship(back_populates="product")

class Route(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_id: Optional[int] = Field(default=None, foreign_key="product.id")
    product: Optional[Product] = Relationship(back_populates="route")
    operations: List["OperationTemplate"] = Relationship(back_populates="route")

class OperationTemplate(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    route_id: int = Field(foreign_key="route.id")
    seq: int
    name: str
    workstation: str
    requires_qc: bool = False
    setup_min: Optional[int] = None
    run_min_per_unit: Optional[float] = None
    route: Optional[Route] = Relationship(back_populates="operations")

class Order(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    number: str = Field(index=True)
    customer: Optional[str] = None
    date_order: datetime = Field(default_factory=datetime.utcnow)
    due_date: Optional[datetime] = None
    comment: Optional[str] = None
    status: str = "OPEN"
    lines: List["OrderLine"] = Relationship(back_populates="order")

class OrderLine(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="order.id")
    product_id: int = Field(foreign_key="product.id")
    qty: float = 0
    order: Optional[Order] = Relationship(back_populates="lines")
    product: Optional[Product] = Relationship()

class WorkOrderStatus(str, enum.Enum):
    NEW = "NEW"
    PLANNED = "PLANNED"
    IN_PROGRESS = "IN_PROGRESS"
    PAUSED = "PAUSED"
    DONE = "DONE"
    CLOSED = "CLOSED"
    CANCELED = "CANCELED"

class OpStatus(str, enum.Enum):
    NOT_STARTED = "NOT_STARTED"
    IN_PROGRESS = "IN_PROGRESS"
    PAUSED = "PAUSED"
    DONE = "DONE"

class WorkOrder(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    number: str = Field(index=True)
    order_id: int = Field(foreign_key="order.id")
    product_id: int = Field(foreign_key="product.id")
    qty_planned: float = 0
    qty_completed: float = 0
    qty_scrap: float = 0
    status: WorkOrderStatus = WorkOrderStatus.NEW
    priority: int = 3
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    notes: Optional[str] = None
    operations: List["WorkOrderOperation"] = Relationship(back_populates="workorder")

class WorkOrderOperation(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    workorder_id: int = Field(foreign_key="workorder.id")
    seq: int
    name: str
    workstation: str
    requires_qc: bool = False
    status: OpStatus = OpStatus.NOT_STARTED
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    produced_qty: float = 0
    scrap_qty: float = 0
    comment: Optional[str] = None
    workorder: Optional[WorkOrder] = Relationship(back_populates="operations")
    quality_checks: List["QualityCheck"] = Relationship(back_populates="operation")

class QualityResult(str, enum.Enum):
    PASS = "PASS"
    FAIL = "FAIL"

class QualityCheck(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    operation_id: int = Field(foreign_key="workorderoperation.id")
    inspector_id: Optional[int] = Field(default=None, foreign_key="user.id")
    result: QualityResult
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = None
    measurements_json: Optional[str] = None
    operation: Optional[WorkOrderOperation] = Relationship(back_populates="quality_checks")

class AuditAction(str, enum.Enum):
    CREATE = "CREATE"
    UPDATE = "UPDATE"
    DELETE = "DELETE"
    STATUS_CHANGE = "STATUS_CHANGE"
    LOGIN = "LOGIN"
    LOGOUT = "LOGOUT"
    OVERRIDE = "OVERRIDE"

class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    ts: datetime = Field(default_factory=datetime.utcnow)
    user_id: Optional[int] = Field(default=None, foreign_key="user.id")
    action: AuditAction
    entity_type: Optional[str] = None
    entity_id: Optional[int] = None
    before_json: Optional[str] = None
    after_json: Optional[str] = None
    ip: Optional[str] = None
