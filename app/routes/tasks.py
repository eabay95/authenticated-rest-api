from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Response,
    status
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Task, User
from app.schemas import (
    TaskCreate,
    TaskUpdate,
    TaskResponse
)


router = APIRouter(
    prefix="/tasks",
    tags=["Tasks"]
)


# ========================
# Ownership helper
# ========================

def get_owned_task(
    task_id: int,
    user_id: int,
    db: Session
) -> Task:

    task = db.scalar(
        select(Task).where(
            Task.id == task_id,
            Task.owner_id == user_id
        )
    )

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


# ========================
# Create task
# ========================

@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(
    data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = Task(
        **data.model_dump(),
        owner_id=current_user.id
    )

    db.add(task)
    db.commit()
    db.refresh(task)

    return task


# ========================
# List tasks
# ========================

@router.get(
    "",
    response_model=list[TaskResponse]
)
def list_tasks(
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = (
        select(Task)
        .where(Task.owner_id == current_user.id)
        .order_by(Task.id)
        .offset(offset)
        .limit(limit)
    )

    return db.scalars(statement).all()


# ========================
# Retrieve task
# ========================

@router.get(
    "/{task_id}",
    response_model=TaskResponse
)
def get_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_owned_task(
        task_id,
        current_user.id,
        db
    )


# ========================
# Update task
# ========================

@router.put(
    "/{task_id}",
    response_model=TaskResponse
)
def update_task(
    task_id: int,
    data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = get_owned_task(
        task_id,
        current_user.id,
        db
    )

    task.title = data.title
    task.description = data.description
    task.completed = data.completed

    db.commit()
    db.refresh(task)

    return task


# ========================
# Delete task
# ========================

@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    task = get_owned_task(
        task_id,
        current_user.id,
        db
    )

    db.delete(task)
    db.commit()

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )