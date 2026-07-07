import os
import uuid
from typing import List, Optional

from app.judge import sandbox
from app.judge.verdict import compare_outputs
from app.models.problem import Problem, TestCase
from app.models.submission import Language, Verdict

JUDGE_CONTAINER_TMP_DIR = "/judge_tmp"
JUDGE_HOST_TMP_DIR = os.environ.get("JUDGE_HOST_TMP_DIR", "/tmp")

PYTHON_IMAGE = "python:3.12-alpine"
CPP_IMAGE = "gcc:13"

RUN_TIMEOUT_SECONDS = 5
COMPILE_TIMEOUT_SECONDS = 20
MEM_LIMIT = "256m"


class JudgeResult:
    def __init__(
        self,
        verdict: Verdict,
        runtime_ms: Optional[int] = None,
        memory_kb: Optional[int] = None,
        error_message: Optional[str] = None,
    ):
        self.verdict = verdict
        self.runtime_ms = runtime_ms
        self.memory_kb = memory_kb
        self.error_message = error_message


def judge(
    problem: Problem, test_cases: List[TestCase], language: Language, source_code: str
) -> JudgeResult:
    work_dir_name = f"submission-{uuid.uuid4().hex}"
    container_dir = os.path.join(JUDGE_CONTAINER_TMP_DIR, work_dir_name)
    host_dir = os.path.join(JUDGE_HOST_TMP_DIR, work_dir_name)
    os.makedirs(container_dir, exist_ok=True)

    try:
        if language == Language.PYTHON:
            return _judge_python(container_dir, host_dir, source_code, test_cases)
        if language == Language.CPP:
            return _judge_cpp(container_dir, host_dir, source_code, test_cases)
        return JudgeResult(Verdict.INTERNAL_ERROR, error_message="Unsupported language")
    finally:
        _cleanup(container_dir)


def _cleanup(container_dir: str) -> None:
    import shutil

    shutil.rmtree(container_dir, ignore_errors=True)


def _run_test_cases(image: str, run_command: str, container_dir: str, host_dir: str, test_cases):
    max_runtime_ms = 0
    memory_kb = None

    for tc in test_cases:
        result = sandbox.run(
            image=image,
            run_command=run_command,
            host_dir=host_dir,
            container_dir=container_dir,
            stdin_data=tc.input_data,
            timeout_seconds=RUN_TIMEOUT_SECONDS,
            mem_limit=MEM_LIMIT,
        )
        max_runtime_ms = max(max_runtime_ms, result.runtime_ms)
        memory_kb = result.memory_kb

        if result.timed_out:
            return JudgeResult(Verdict.TIME_LIMIT_EXCEEDED, max_runtime_ms, memory_kb)
        if result.exit_code != 0:
            return JudgeResult(
                Verdict.RUNTIME_ERROR, max_runtime_ms, memory_kb, result.stderr[:2000]
            )
        if not compare_outputs(result.stdout, tc.expected_output):
            return JudgeResult(Verdict.WRONG_ANSWER, max_runtime_ms, memory_kb)

    return JudgeResult(Verdict.ACCEPTED, max_runtime_ms, memory_kb)


def _judge_python(container_dir, host_dir, source_code, test_cases):
    with open(os.path.join(container_dir, "main.py"), "w") as f:
        f.write(source_code)

    return _run_test_cases(PYTHON_IMAGE, "python3 main.py", container_dir, host_dir, test_cases)


def _judge_cpp(container_dir, host_dir, source_code, test_cases):
    with open(os.path.join(container_dir, "main.cpp"), "w") as f:
        f.write(source_code)

    compile_result = sandbox.run(
        image=CPP_IMAGE,
        run_command="g++ -O2 -o main main.cpp",
        host_dir=host_dir,
        container_dir=container_dir,
        stdin_data="",
        timeout_seconds=COMPILE_TIMEOUT_SECONDS,
        mem_limit=MEM_LIMIT,
    )
    if compile_result.timed_out or compile_result.exit_code != 0:
        return JudgeResult(
            Verdict.COMPILATION_ERROR, error_message=compile_result.stderr[:2000] or None
        )

    return _run_test_cases(CPP_IMAGE, "./main", container_dir, host_dir, test_cases)
