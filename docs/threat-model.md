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

  client -->|F1 HTTPS JSON requests| api
  api -->|F2 read and write tasks| db
  api -->|F3 log lines| logs
  dev -->|F4 push code and workflow| repo
  repo -->|F5 code and workflow on trigger| ci
  ci -->|F6 deployment, planned| api
  ci -->|F7 test report artifact| repo
```

| Flow | From → To | What moves | Crosses a boundary? |
|------|-----------|------------|---------------------|
| F1 | API client → TaskBoard API | HTTP requests with task data and, later, an API key | Yes (Internet → runtime) |
| F2 | TaskBoard API → Tasks DB | Tasks read and written | No |
| F3 | TaskBoard API → Logs | Log lines | No |
| F4 | Developer → Git repository | Code, tests, workflow files | No (inside the delivery chain) |
| F5 | Git repository → CI runner | Code and workflow, run on every push and pull request | No |
| F6 | CI runner → TaskBoard API | Deployment (not yet built, planned for a later session) | Yes (delivery chain → runtime) |
| F7 | CI runner → Git repository | Test report artifact and check results | No |

## 2. Threats

## 3. Accepted risks