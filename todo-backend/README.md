# todo-backend

Stores the todos of "The project" (see `../the-project`). They are saved in a Postgres database, so they survive restarts. Postgres runs as a StatefulSet with one replica (`manifests/postgres-statefulset.yaml`) and its own volume. The app waits for it on startup, and responds with status 503 if it can't be reached later.

- `GET /todos`: returns all the todos, as `[{"id": 1, "text": "Learn Kubernetes"}]`.
- `POST /todos`: creates a todo from `{"text": "Learn Kubernetes"}` and returns it. The text must be 1 to 140 characters (`TODO_MAX_LENGTH`).

## Configuration

Everything is passed as environment variables. They are all required, the app doesn't start if one is missing.

| Variable | Description | Defined in |
| --- | --- | --- |
| `HOST`, `PORT` | Address the server listens on | `manifests/deployment.yaml` |
| `TODO_MAX_LENGTH` | Maximum characters of a todo, also used by "The project" | `manifests/configmap.yaml` |
| `LOG_TEXT_MAX_LENGTH` | Characters of a todo shown in the logs, longer ones are cut | `manifests/configmap.yaml` |
| `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGCONNECT_TIMEOUT` | Database connection | `manifests/configmap.yaml` |
| `DATABASE_RETRY_SECONDS` | Time between attempts, while waiting for the database on startup | `manifests/configmap.yaml` |
| `PGPASSWORD` | Database password | Secret `todo-backend-postgres-secret` (see "How to deploy") |

After changing the ConfigMap, restart the pods that use it:

```
kubectl rollout restart deployment/todo-backend deployment/the-project -n project
```

## How to deploy

It runs in the `project` namespace, deploy that first (see `../namespaces`).

Create the database password. It is kept out of git, so this is done once per cluster:

```
kubectl create secret generic todo-backend-postgres-secret -n project --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 16)"
```

Then:

```
docker build -t uni-helsinki-kubernetes-todo-backend .

k3d image import uni-helsinki-kubernetes-todo-backend

kubectl apply -f manifests
```

## How to access

"The project" Ingress sends `/todos` to this service, so deploy that too (see `../the-project`). Then:

```
curl http://localhost:8081/todos
curl -X POST -H "Content-Type: application/json" -d '{"text": "Learn Kubernetes"}' http://localhost:8081/todos
```

## Logs

Every todo sent to the backend is logged, also the ones that are not allowed:

```
Todo received (16 characters): "Learn Kubernetes"
Todo saved, id 1
Todo rejected, String should have at most 140 characters (141 characters): "xxx..."
```

Send a too long todo, it must respond with status 422:

```
curl -i -X POST -H "Content-Type: application/json" -d "{\"text\": \"$(printf 'x%.0s' $(seq 141))\"}" http://localhost:8081/todos
```

Then find it in Grafana (Explore, with Loki as the data source):

```
{namespace="project", container="todo-backend"} |= "Todo rejected"
```

Use `|= "Todo"` to see all of them.

## How to check the database

Wait until it is ready:

```
kubectl rollout status statefulset/todo-backend-postgres -n project
```

Connect to it from a stand-alone pod, which is removed on exit:

```
PASSWORD=$(kubectl get secret todo-backend-postgres-secret -n project -o jsonpath='{.data.POSTGRES_PASSWORD}' | base64 -d)

kubectl run psql-debug -it --rm --restart=Never --image=postgres:17 -n project -- psql "postgres://todos:$PASSWORD@todo-backend-postgres-svc:5432/todos"
```

Then `SELECT * FROM todos;` shows the saved todos.
