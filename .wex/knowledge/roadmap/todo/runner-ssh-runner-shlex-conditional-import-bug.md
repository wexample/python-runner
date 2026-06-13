# shlex used outside its conditional import scope in SshRunner.execute

**Source**: `packages/runner/src/wexample_runner/runner/ssh_runner.py:65`
**Agent**: agent:performance
**Bucket**: bug
**Severity**: bug

## Symptom
`import shlex` is placed inside `if isinstance(cmd, list):` (line 65), but `shlex.quote()` is referenced on lines 70 and 73 which execute regardless of `cmd` type. When `cmd` is a string and `workdir` or `env` is provided, a `NameError: name 'shlex' is not defined` is raised at runtime.

## Suggested direction
Move `import shlex` to module level (or at minimum to the top of the `execute` method body before any conditional) so all branches have access to it. The performance agent cannot touch imports; this fix must be applied by the operator or another pass.
