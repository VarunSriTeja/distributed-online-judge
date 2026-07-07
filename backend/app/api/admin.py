from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.problem import Problem, TestCase
from app.models.user import User
from app.schemas.problem import (
    ProblemCreate,
    ProblemResponse,
    ProblemUpdate,
    TestCaseCreate,
    TestCaseResponse,
)

router = APIRouter(prefix="/admin/problems", tags=["admin"])


def _get_problem_or_404(problem_id: int, db: Session) -> Problem:
    problem = db.get(Problem, problem_id)
    if not problem:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Problem not found")
    return problem


@router.post("", response_model=ProblemResponse, status_code=status.HTTP_201_CREATED)
def create_problem(
    problem_in: ProblemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    existing = db.query(Problem).filter(Problem.slug == problem_in.slug).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Slug already exists")

    problem = Problem(**problem_in.model_dump(), created_by=current_user.id)
    db.add(problem)
    db.commit()
    db.refresh(problem)
    return problem


@router.put("/{problem_id}", response_model=ProblemResponse)
def update_problem(
    problem_id: int,
    problem_in: ProblemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    problem = _get_problem_or_404(problem_id, db)

    updates = problem_in.model_dump(exclude_unset=True)
    if "slug" in updates and updates["slug"] != problem.slug:
        existing = db.query(Problem).filter(Problem.slug == updates["slug"]).first()
        if existing:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Slug already exists")

    for field, value in updates.items():
        setattr(problem, field, value)

    db.commit()
    db.refresh(problem)
    return problem


@router.delete("/{problem_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_problem(
    problem_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    problem = _get_problem_or_404(problem_id, db)
    db.delete(problem)
    db.commit()


@router.post(
    "/{problem_id}/testcases",
    response_model=TestCaseResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_testcase(
    problem_id: int,
    testcase_in: TestCaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    _get_problem_or_404(problem_id, db)

    testcase = TestCase(**testcase_in.model_dump(), problem_id=problem_id)
    db.add(testcase)
    db.commit()
    db.refresh(testcase)
    return testcase


@router.get("/{problem_id}/testcases", response_model=List[TestCaseResponse])
def list_testcases(
    problem_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    _get_problem_or_404(problem_id, db)
    return db.query(TestCase).filter(TestCase.problem_id == problem_id).all()
