# Scan triage

Findings from the security scans of session 4, on the branch `feature/debug-tools`
(planted pull request "feat: add debug endpoints for the support team").
Decisions: **Fix** (change or remove the code), **False positive** (pattern present but
not dangerous here, made explicit in the code), **Accept** (real but low risk, with a
reason and a review date).

| ID | Tool | Rule | Location | Severity / confidence | Decision | Reason | Fixed in |
|----|------|------|----------|-----------------------|----------|--------|----------|
| F1 | Bandit | B602 | app/routers/debug.py:15 | High / High | Fix (eliminate) | `host` goes into a shell command: `/debug/ping?host=example.com;cat /etc/passwd` runs `cat` on the server (command injection, OWASP A05). A list of arguments without a shell would stop the injection, but a public API has no reason to run commands on its server at all, so the endpoint is removed. | fix(security): address Bandit findings in debug router |
| F2 | Bandit | B307 | app/routers/debug.py:22 | Medium / High | Fix (eliminate) | `eval(expression)` runs any Python sent by the caller, e.g. `__import__('os').system('id')`: remote code execution. A calculator is not a TaskBoard feature, so the endpoint is removed rather than replaced by `ast.literal_eval`. | same commit |
| F3 | Bandit | B324 | app/routers/debug.py:28 | High / High | False positive, made explicit in code | MD5 is only used as a cache key (ETag) for the front end, never to protect a password or a signature. The call now passes `usedforsecurity=False`, which states the intent and makes Bandit stop reporting it, without any `# nosec`. | same commit |
| F4 | Bandit | B105 | app/routers/debug.py:9 | Low / Medium | Fix (eliminate) | A token written in the code is readable by anyone who can read the repository (it is public) and stays in Git history (see Step 4). A value like this belongs in an environment variable, as `TASKBOARD_API_KEY` since session 3. Moreover, a public endpoint must not tell anyone whether a token is the admin one (it lets an attacker test guesses), so `/debug/admin` and `ADMIN_TOKEN` are removed. | same commit |
| F5 | Bandit | B404 | app/routers/debug.py:3 | Low / High | Fix (resolved by F1) | Only a warning that `subprocess` is imported. Once `/debug/ping` is removed, the import is no longer needed and the finding disappears. | same commit |
| F6 | Manual review | (none) | app/main.py, app/routers/debug.py | High (bypasses SR-1 / T1) | Fix | The planted `debug` router was registered without the API key dependency, so `/debug/*` was open to anyone on the Internet. The router now has `dependencies=[Depends(require_api_key)]`, verified by `tests/test_debug.py`. | same commit |
| F7 | pip-audit | PYSEC-2026-1471 (+ 1472, 1473, 1474, 1475) | requirements.txt (jinja2 3.1.2) | 5.4 Medium (1471, per osv.dev) | Fix (remove) | Five Jinja2 advisories: sandbox breakout and code execution through template content, and XSS via `xmlattr`. `jinja2` is not imported anywhere in `app/` or `tests/`, so TaskBoard does not use it; removing the dependency removes all five. | fix(deps): remove or upgrade vulnerable dependencies |

## Answers to the questions

- **B101 (`assert`) in tests.** In application code an `assert` is removed when Python runs
  with optimisations (`python -O`), so a check based on it silently disappears in
  production; in pytest tests, `assert` is the normal way to state what is expected and
  test code never runs in production, so the 34 B101 findings in `tests/` are not a
  problem and we scan only `app/`.
- **B105 and the `-ll` threshold.** No: B105 is reported with Low severity, and the CI gate
  `bandit -r app -ll -ii` only fails on Medium or higher, so it would not have stopped the
  hardcoded token. A secret scanner (gitleaks, Step 4) is better placed to catch it,
  including in the Git history.


## SCA: reading one advisory

**PYSEC-2026-1471, "Jinja2 vulnerable to sandbox breakout through attr filter selecting format method"** (osv.dev, PyPI/jinja2, severity 5.4 Medium, fixed in 3.1.6)
- **What an attacker can do:** if they control the content of a Jinja template, they can use the `|attr` filter to get the string `format` method and escape the sandbox, which lets them execute arbitrary Python code on the server.
- **When TaskBoard is exposed:** only if the application renders templates written by an attacker. TaskBoard renders no template and does not import `jinja2`, so it is not exposed today. The risk would come back with the planned HTML export if user input ended up in a template.
