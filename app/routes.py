from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Todo
from app.schemas import TodoCreate, TodoResponse, TodoUpdate


router = APIRouter(prefix="/todos", tags=["todos"])

DbSession = Annotated[Session, Depends(get_db)]


def get_todo_or_404(todo_id: int, db: Session) -> Todo:
    todo = db.get(Todo, todo_id)

    if todo is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo {todo_id} not found",
        )

    return todo
@router.post("", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
def create_todo(payload: TodoCreate, db: DbSession):
    todo = Todo(**payload.model_dump())

    db.add(todo)
    db.commit()
    db.refresh(todo)

    return todo

@router.get("", response_model=list[TodoResponse])
def list_todos(db: DbSession):
    return db.scalars(select(Todo).order_by(Todo.id)).all()


@router.get("/{todo_id}", response_model=TodoResponse)
def get_todo(todo_id: int, db: DbSession):
    return get_todo_or_404(todo_id, db)

@router.put("/{todo_id}", response_model=TodoResponse)
def update_todo(todo_id: int, payload: TodoUpdate, db: DbSession):
    todo = get_todo_or_404(todo_id, db)

    todo.title = payload.title
    todo.description = payload.description
    todo.is_completed = payload.is_completed

    db.commit()
    db.refresh(todo)

    return todo
@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(todo_id: int, db: DbSession):
    todo = get_todo_or_404(todo_id, db)

    db.delete(todo)
    db.commit()