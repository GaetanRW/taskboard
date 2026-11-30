# TaskBoard — initial security notes

| Question | Our answer |
| --- | --- |
| What data does the application handle? | Task titles, descriptions, statuses and IDs. Later: users and task owners. |
| Who should be able to create, update or delete a task? | Not defined yet: today anyone can delete any task (no authentication). Later: only the owner. |
| Which inputs come from users? | JSON body (title, description, status) and the path parameter task_id. |
| What abuses are possible today? | Invalid data, enumeration of IDs, unauthorised modification or deletion, very large payloads, memory saturation by mass creation of tasks (no cap on the number of tasks or on request size). |
| What secrets could appear in this project later? | Database password, SECRET_KEY, API tokens, cloud credentials. |
| Which controls already exist, and which test proves each? | Title validation (test_blank_title_is_rejected, test_title_over_max_length_is_rejected), status validation (test_invalid_status_is_rejected), ID validation (test_non_positive_id_is_rejected), unknown fields rejected (test_unknown_field_is_rejected), null title on PATCH rejected (test_patch_null_title_is_rejected). Also .gitignore, .env.example, protected main and peer review. |
| What automated control should we add next? | CI running the tests, SAST, SCA (dependency scanning), secret scanning, security gates. Also: request size limit and rate limiting. |

## Why .gitignore before the first git add .

A file committed once (a .env with a secret, a .venv) stays in the Git history even if deleted later. .gitignore must exist first so such files are never added.