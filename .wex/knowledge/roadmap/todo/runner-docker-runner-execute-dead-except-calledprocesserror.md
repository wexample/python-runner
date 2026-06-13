# Dead `except CalledProcessError` branch in `execute`

**Source**: `packages/runner/src/wexample_runner/runner/docker_runner.py:113`
**Agent**: agent:performance
**Bucket**: restructure
**Severity**: bug

## Symptom
`shell_run` is called with `check=False`, so `subprocess.CalledProcessError` is never raised by that call. The `except` block at line 113 is unreachable dead code that silently hides the real error-handling intent.

## Suggested direction
Either switch to `check=True` so the exception can actually be raised, or remove the `try/except` entirely and rely on the `RunnerResult` return path that already captures non-zero exit codes.
