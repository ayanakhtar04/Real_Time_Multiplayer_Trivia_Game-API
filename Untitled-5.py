from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Any, List

from ... import crud, models, schemas
from ...database import get_db

router = APIRouter()

@router.post("/questions/", response_model=schemas.Question)
def create_question(question: schemas.QuestionCreate, db: Session = Depends(get_db)):
    return crud.create_question(db=db, question=question)

@router.get("/questions/random", response_model=schemas.Question)
def read_random_question(db: Session = Depends(get_db)):
    question = crud.get_random_question(db=db)
    if question is None:
        raise HTTPException(status_code=404, detail="No questions found")
    return question
