from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.core.security import get_current_user, require_role
from app.db.session import get_db
from app.models import User
from app.schemas.command import BurialCreateCommand, BurialUpdateCommand
from app.schemas.query import BurialDetailOut
from app.services.commands.burials import create_burial_command, update_burial_command

router = APIRouter(
    prefix="/commands/burials",
    tags=["burial-commands"],
    dependencies=[Depends(require_role("manager", "admin"))],
)

@router.post("", response_model=BurialDetailOut)
def create_burial(
    payload: BurialCreateCommand,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    burial, task_id = create_burial_command(db, user, payload, request.client.host if request.client else None)
    response.headers["X-Stats-Task-Id"] = task_id
    return burial


@router.put("/{burial_id}", response_model=BurialDetailOut)
def update_burial(
    burial_id: int,
    payload: BurialUpdateCommand,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    burial, task_id = update_burial_command(db, user, burial_id, payload, request.client.host if request.client else None)
    response.headers["X-Stats-Task-Id"] = task_id
    return burial
