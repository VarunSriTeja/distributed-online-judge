from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.problem import Problem
from app.schemas.problem import ProblemResponse

router = APIRouter(prefix="/problems", tags=["problems"])


@router.get("", response_model=List[ProblemResponse])
def list_problems(db: Session = Depends(get_db)):
    return db.query(Problem).all()


@router.get("/{slug}", response_model=ProblemResponse)
def get_problem_by_slug(slug: str, db: Session = Depends(get_db)):
    problem = db.query(Problem).filter(Problem.slug == slug).first()
    if not problem:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Problem not found")
    return problem
