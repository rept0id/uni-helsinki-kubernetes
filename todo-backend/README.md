# todo-backend

Stores the todos of "The project" (see `../the-project`). They are kept in memory, so they are lost when the pod restarts.

- `GET /todos`: returns all the todos, as `[{"id": 1, "text": "Learn Kubernetes"}]`.
- `POST /todos`: creates a todo from `{"text": "Learn Kubernetes"}` and returns it. The text must be 1 to 140 characters (`TODO_MAX_LENGTH`).

## Configuration

Everything is passed as environment variables. They are all required, the app doesn't start if one is missing.

| Variable | Description | Defined in |
| --- | --- | --- |
| `HOST`, `PORT` | Address the server listens on | `manifests/deployment.yaml` |
| `TODO_MAX_LENGTH` | Maximum characters of a todo, also used by "The project" | `manifests/configmap.yaml` |

After changing the ConfigMap, restart the pods that use it:

```
kubectl rollout restart deployment/todo-backend deployment/the-project -n project
```

## How to deploy

It runs in the `project` namespace, deploy that first (see `../namespaces`).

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
