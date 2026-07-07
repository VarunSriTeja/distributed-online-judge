from app.db.session import SessionLocal
from app.judge.runner import judge
from app.models.problem import Problem, TestCase
from app.models.submission import Submission, SubmissionStatus, Verdict
from app.workers.celery_app import celery_app


@celery_app.task(name="judge_submission")
def judge_submission(submission_id: int) -> None:
    db = SessionLocal()
    try:
        submission = db.get(Submission, submission_id)
        if not submission:
            return

        submission.status = SubmissionStatus.RUNNING
        db.commit()

        problem = db.get(Problem, submission.problem_id)
        test_cases = (
            db.query(TestCase)
            .filter(TestCase.problem_id == submission.problem_id)
            .order_by(TestCase.id)
            .all()
        )

        result = judge(problem, test_cases, submission.language, submission.source_code)

        submission.status = SubmissionStatus.COMPLETED
        submission.verdict = result.verdict
        submission.runtime_ms = result.runtime_ms
        submission.memory_kb = result.memory_kb
        submission.error_message = result.error_message
        db.commit()
    except Exception as exc:
        db.rollback()
        submission = db.get(Submission, submission_id)
        if submission:
            submission.status = SubmissionStatus.FAILED
            submission.verdict = Verdict.INTERNAL_ERROR
            submission.error_message = str(exc)
            db.commit()
    finally:
        db.close()
