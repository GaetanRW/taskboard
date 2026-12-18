# TaskBoard threat model

## 1. Data flow diagram

```mermaid
flowchart LR
  subgraph internet [Internet, untrusted]
    client[API client]
  end

  subgraph runtime [TaskBoard runtime]
    api([TaskBoard API])
    db[(Tasks DB)]
    logs[(Logs)]
  end

  subgraph delivery [Delivery chain]
    dev[Developer]
    repo[(Git repository)]
    ci([CI runner])
  end

  client -->|"F1 HTTPS JSON requests + X-API-Key"| api
  api -->|F2 read and write tasks| db
  api -->|F3 log lines| logs
  dev -->|F4 push code and workflow| repo
  repo -->|F5 code and workflow on trigger| ci
  ci -->|F6 deployment, planned| api
  ci -->|F7 test report artifact| repo
```

| Flow | From → To | What moves | Crosses a boundary? |
|------|-----------|------------|---------------------|
| F1 | API client → TaskBoard API | HTTP requests with task data and the API key (`X-API-Key` header) | Yes (Internet → runtime) |
| F2 | TaskBoard API → Tasks DB | Tasks read and written | No |
| F3 | TaskBoard API → Logs | Log lines | No |
| F4 | Developer → Git repository | Code, tests, workflow files | No (inside the delivery chain) |
| F5 | Git repository → CI runner | Code and workflow, run on every push and pull request | No |
| F6 | CI runner → TaskBoard API | Deployment (not yet built, planned for a later session) | Yes (delivery chain → runtime) |
| F7 | CI runner → Git repository | Test report artifact and check results | No |

## 2. Threats

Scale: L = likelihood, I = impact, 1 to 3. Risk = L × I. Sorted by risk, highest first.

| ID | Element | STRIDE | Threat | L | I | Risk | Response |
|----|---------|--------|--------|---|---|------|----------|
| T1 | F1 Client → API | S | Anyone on the Internet can call every `/tasks` endpoint: there is no authentication, so an anonymous attacker reads, edits and deletes all tasks | 3 | 3 | 9 | Mitigated: SR-1 (API key on `/tasks`, fail closed, verified by `tests/test_auth.py`) |
| T2 | TaskBoard API | E | Any caller can update or delete any task by guessing its sequential ID (`/tasks/1`, `/tasks/2`…): there is no ownership check (OWASP API1, BOLA) | 3 | 3 | 9 | Mitigate (planned): SR-2 (ownership check when user accounts are added) |
| T3 | TaskBoard API | D | An attacker sends thousands of `POST /tasks` requests; the in-memory store grows until the process runs out of memory and the service stops for everyone (OWASP API4) | 3 | 3 | 9 | Mitigate (planned): SR-3 (rate limiting and a maximum number of tasks) |
| T4 | F1 Client → API | I | If the API is deployed over plain HTTP, anyone on the network path reads the tasks and, after Step 4, the API key in the `X-API-Key` header | 2 | 3 | 6 | Mitigate (planned): HTTPS only, TLS at the reverse proxy |
| T5 | CI runner | T | The maintainer account of a third-party action is compromised and a tag is moved to malicious code that runs in our CI runner | 2 | 3 | 6 | Mitigate: actions pinned by commit SHA (done, session 2); Dependabot for updates |
| T6 | CI runner | E | Code from a pull request runs in the workflow; if the `GITHUB_TOKEN` had write rights, it could push to the repository or change releases | 2 | 3 | 6 | Mitigate: `permissions: contents: read` and `persist-credentials: false` (done, session 2) |
| T7 | Git repository | I | A developer commits a real `.env` or key; the repository is public, so anyone can read it, and it stays in Git history even after deletion | 2 | 3 | 6 | Mitigate: SR-5 (`.gitignore` and `.env.example` done; secret scanning planned) |
| T8 | Logs | R | A user deletes tasks and nothing records who did it or when, so the action cannot be traced or proven | 3 | 2 | 6 | Mitigate (planned): SR-4 (one audit log line per deletion, task ID and time) |
| T9 | Git repository | T | An attacker steals a collaborator's GitHub token or SSH key and tries to push malicious code to `main` | 1 | 3 | 3 | Mitigate: protected `main`, 1 required approval, 4 required checks (done) |
| T10 | Logs | I | The API logs full request headers; the API key ends up in the logs and anyone with log access can reuse it | 1 | 3 | 3 | Mitigate: never log the `X-API-Key` header |
| T11 | Tasks DB | T | Once a real database replaces the in-memory store, a title containing SQL is concatenated into a query and modifies or deletes all tasks | 1 | 3 | 3 | Mitigate (planned): parameterised queries or an ORM only |
| T12 | CI runner | D | A pull request introduces a test with an infinite loop; the job runs for hours, blocks other runs and burns CI minutes | 2 | 1 | 2 | Mitigate: `timeout-minutes` and `concurrency` (done, session 2) |
| T13 | Developer | R | A developer sets another person's name in `git config` and commits under their identity; commits are not signed | 2 | 1 | 2 | Accept (see section 3) |
| T14 | TaskBoard API | I | Validation errors (422) echo the submitted input and field names, which tells an attacker about the internal schema | 2 | 1 | 2 | Accept (see section 3) |

## 3. Accepted risks

- **T13 (unsigned commits):** every change reaches `main` only through a pull request opened and approved from authenticated GitHub accounts, so a fake author name cannot bypass review. Revisit when the team grows beyond two people or when releases are signed.
- **T14 (verbose validation errors):** the schema is already public (Swagger UI, public repository), so the errors reveal nothing secret. Revisit before a production deployment, together with the safe-errors bonus task.



## 4. Review

**1. Does the diagram still match `main`?**
Yes, after updating F1: the diagram and the flow table now show the `X-API-Key` header, which matches `app/security.py` and the router. No other flow changed: there are still no user accounts and no external service, and the deployment flow (F6) is marked as planned.

**2. Did we cover every STRIDE letter and every element?**
All six letters appear: S (T1), T (T5, T9, T11), R (T8, T13), I (T4, T7, T10, T14), D (T3, T12), E (T2, T6). Every element is the target of at least one threat: API client and API (T1 to T4, T14), Tasks DB (T11), Logs (T8, T10), Developer (T13), Git repository (T7, T9), CI runner (T5, T6, T12). Six threats concern the delivery chain (T5, T6, T7, T9, T12, T13).

**3. Is every threat with a risk of 6 or more handled?**
- T1 (9): mitigated by SR-1, verified in CI.
- T2 (9): planned, SR-2, needs user accounts first.
- T3 (9): planned, SR-3 (rate limit and maximum number of tasks).
- T4 (6): planned, HTTPS only, TLS at the reverse proxy, at deployment time.
- T5 (6): mitigated, actions pinned by commit SHA.
- T6 (6): mitigated, read-only `GITHUB_TOKEN` and `persist-credentials: false`.
- T7 (6): partly mitigated (`.gitignore`, `.env.example`, manual review of every PR), secret scanning planned.
- T8 (6): planned, SR-4, audit log (bonus task).
Nothing at risk 6 or more is accepted. The two accepted risks (T13, T14) are rated 2 and justified in section 3.

**4. Is at least one mitigation verified by a test that runs in CI?**
Yes. SR-1 is verified by the five tests of `tests/test_auth.py`, which run in the pipeline with a fake key written in the test code. The gate was proven: the temporary fail-open commit `16f5b28` turned the pipeline red because `test_fails_closed_without_configured_key` failed, and the revert `743b724` turned it green again before PR #10 was merged. Coverage is 100 % (threshold 80 %).

**5. What would make us update this model?**
- Adding user accounts: T2 becomes real, SR-1 (one shared key) is no longer enough, and a new spoofing and credential-storage threat appears.
- Adding a deployment step (session 5): new flows and a new trust zone (hosting, secrets store), and T4 (HTTPS) must be re-scored.

**6. Which threat did my partner find that I missed?**
My partner found T[numéro]: [une phrase : qui fait quoi, et ce qui est perdu]. I had not considered it because [raison courte, par exemple "I focused on the API and not on the delivery chain"].

**Residual risk after SR-1.** T1 is mitigated, not eliminated: the API uses one shared key with no rotation and no per-user identity, so a leaked key gives full access and actions cannot be attributed to a person. SR-2 depends on user accounts, and SR-4 (audit log) will only become fully useful once callers have distinct identities.