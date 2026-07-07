import os
import time

import docker
from docker.errors import APIError, ImageNotFound

MEMORY_KB_PLACEHOLDER = 1024

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = docker.from_env()
    return _client


def _ensure_image(client, image: str) -> None:
    try:
        client.images.get(image)
    except ImageNotFound:
        client.images.pull(image)


def _read_file(path: str) -> str:
    try:
        with open(path, "r") as f:
            return f.read()
    except FileNotFoundError:
        return ""


class ExecutionResult:
    def __init__(self, exit_code, stdout, stderr, timed_out, runtime_ms):
        self.exit_code = exit_code
        self.stdout = stdout
        self.stderr = stderr
        self.timed_out = timed_out
        self.runtime_ms = runtime_ms
        self.memory_kb = MEMORY_KB_PLACEHOLDER


def run(
    image: str,
    run_command: str,
    host_dir: str,
    container_dir: str,
    stdin_data: str,
    timeout_seconds: int,
    mem_limit: str = "256m",
) -> ExecutionResult:
    with open(os.path.join(container_dir, "stdin.txt"), "w") as f:
        f.write(stdin_data or "")

    shell_command = f"{run_command} < stdin.txt > stdout.txt 2> stderr.txt; echo $? > exit_code.txt"

    client = _get_client()
    _ensure_image(client, image)

    container = client.containers.run(
        image,
        ["sh", "-c", shell_command],
        working_dir="/sandbox",
        volumes={host_dir: {"bind": "/sandbox", "mode": "rw"}},
        network_disabled=True,
        mem_limit=mem_limit,
        detach=True,
    )

    start = time.monotonic()
    timed_out = False
    try:
        container.wait(timeout=timeout_seconds)
    except Exception:
        timed_out = True
        try:
            container.kill()
        except APIError:
            pass
    runtime_ms = int((time.monotonic() - start) * 1000)

    try:
        container.remove(force=True)
    except APIError:
        pass

    if timed_out:
        return ExecutionResult(None, "", "", True, runtime_ms)

    stdout = _read_file(os.path.join(container_dir, "stdout.txt"))
    stderr = _read_file(os.path.join(container_dir, "stderr.txt"))
    exit_code_raw = _read_file(os.path.join(container_dir, "exit_code.txt")).strip()
    exit_code = int(exit_code_raw) if exit_code_raw.isdigit() else 1

    return ExecutionResult(exit_code, stdout, stderr, False, runtime_ms)
