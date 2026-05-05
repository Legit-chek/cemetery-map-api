from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import User
from app.schemas.command import MapBurialCreateCommand
from app.schemas.query import BurialDetailOut
from app.services.commands.map_burials import create_map_burial_command

router = APIRouter(
    prefix="/commands/map",
    tags=["map-commands"],
    dependencies=[Depends(require_role("manager", "admin"))],
)


@router.post("/burials", response_model=BurialDetailOut)
def create_map_burial(
    payload: MapBurialCreateCommand,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    burial, place_id, task_id = create_map_burial_command(db, user, payload, request.client.host if request.client else None)
    response.headers["X-Burial-Place-Id"] = str(place_id)
    response.headers["X-Stats-Task-Id"] = task_id
    return burial
