from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from app.core.database import get_db
from app.models.models import OperationLog, OperationType, User
from app.schemas.schemas import OperationLogOut
from app.routers.auth import get_current_user

router = APIRouter()

@router.get("", response_model=List[OperationLogOut])
def list_operation_logs(
    skip: int = 0,
    limit: int = 100,
    operation_type: Optional[str] = None,
    operator_id: Optional[int] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):
    from datetime import datetime
    q = db.query(OperationLog).order_by(desc(OperationLog.created_at))
    if operation_type:
        q = q.filter(OperationLog.operation_type == operation_type)
    if operator_id:
        q = q.filter(OperationLog.operator_id == operator_id)
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
            q = q.filter(OperationLog.created_at >= start)
        except ValueError:
            pass
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d")
            from datetime import timedelta
            end = end + timedelta(days=1)
            q = q.filter(OperationLog.created_at < end)
        except ValueError:
            pass
    return q.offset(skip).limit(limit).all()

@router.get("/types")
def get_operation_types(current_user=Depends(get_current_user)):
    return [
        {"value": t.value, "label": {
            "inbound_create": "创建入库单",
            "inbound_receive": "入库收货",
            "outbound_create": "创建出库单",
            "outbound_ship": "出库发货",
            "inventory_move": "库存移库",
            "pick_create": "创建拣货波次",
            "pick_start": "开始拣货",
            "pick_confirm": "拣货确认",
        }.get(t.value, t.value)}
        for t in OperationType
    ]
