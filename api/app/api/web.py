from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import User
from app.schemas.web import DashboardOut, MapEditorOut
from app.services.queries.dashboard import get_dashboard_query
from app.services.queries.map_editor import get_map_editor_workspace_query

router = APIRouter(
    prefix="/web",
    tags=["web-bff"],
    dependencies=[Depends(require_role("manager", "admin"))],
)


@router.get("/dashboard", response_model=DashboardOut)
def get_dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return get_dashboard_query(db, user)


@router.get("/cemeteries/{cemetery_id}/map-editor", response_model=MapEditorOut)
def get_map_editor_workspace(
    cemetery_id: int,
    quarter_id: int | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return get_map_editor_workspace_query(db, user, cemetery_id, quarter_id)
