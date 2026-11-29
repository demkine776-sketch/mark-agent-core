# Mark Agent Core Rules

1. **No debug.log:** Never attempt to read or write a non-existent `debug.log`.
2. **FFmpeg GEQ:** Always use lowercase `x`, `y`, `t` in `geq` expressions.
3. **Pre-commit:** Always run `py_compile` on files before committing.
4. **Read First:** Always read the current file content before applying any changes.
5. **Concurrency:** Only one active workflow run at a time (enforced via `concurrency` in workflow).
