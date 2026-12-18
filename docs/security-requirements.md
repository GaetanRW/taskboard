# TaskBoard security requirements

Each requirement comes from a threat of docs/threat-model.md and can be checked with a request or a test.

## SR-1 · Every /tasks request is authenticated

- Threat: T1 (spoofing, risk 9)
- Requirement: The API rejects every request to /tasks that does not carry a valid API key in the X-API-Key header, with status 401. If no key is configured on the server, the API rejects every request to /tasks with status 503. GET /health stays public.
- ASVS 5.0: V6 Authentication
- Verified by: tests/test_auth.py (Step 4)
- Abuse story: As an anonymous attacker, I send GET /tasks without any key so that I can read every task. Expected result: 401, no data.

## SR-2 · A task can only be changed by its owner

- Threat: T2 (elevation of privilege, risk 9)
- Requirement: Once user accounts exist, the API only lets the owner of a task read, update or delete it, and answers 404 for the tasks of other users, so that sequential IDs cannot be used to reach them.
- ASVS 5.0: V8 Authorization
- Verified by: not yet (planned when user accounts are added)
- Abuse story: As an authenticated user, I send DELETE /tasks/1 for a task that belongs to someone else so that I can destroy their work. Expected result: 404, the task is unchanged.

## SR-3 · The service limits the load a single client can create

- Threat: T3 (denial of service, risk 9)
- Requirement: The API limits the number of requests per client and the total number of stored tasks, and answers 429 when a limit is exceeded, so that the memory of the process cannot be exhausted by mass creation.
- ASVS 5.0: V2 Validation and Business Logic
- Verified by: not yet (planned for a later session)
- Abuse story: As an attacker with a valid key, I send thousands of POST /tasks requests so that the service runs out of memory for everyone. Expected result: 429 once the limit is reached, the service stays available.

## SR-4 · Every task deletion leaves an audit trail

- Threat: T8 (repudiation, risk 6)
- Requirement: Each successful DELETE /tasks/{id} writes one log line with the task ID and the time. The log never contains the X-API-Key value.
- ASVS 5.0: V16 Security Logging and Error Handling
- Verified by: not yet (planned, bonus task Audit log with a caplog test)
- Abuse story: As a user who deleted a task, I later deny having done it so that nobody can prove what happened. Expected result: the log shows a line with the task ID and the time of the deletion.

## SR-5 · No real secret is stored in the repository

- Threat: T7 (information disclosure, risk 6)
- Requirement: Real secrets (API key, database password) are never committed. .env is ignored by Git, .env.example contains placeholders only, and tests use a fake key written in the test code.
- ASVS 5.0: V13 Configuration
- Verified by: manual review of every pull request (git log -p, .gitignore, .env.example); automatic secret scanning planned for a later session
- Abuse story: As an attacker reading the public repository, I search the history for keys and passwords so that I can reuse them against the deployed API. Expected result: only the placeholder change-me and the fake test key are found.