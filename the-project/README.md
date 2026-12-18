# the-project

Shows a random picture from [Lorem Picsum](https://picsum.photos). The picture is cached in a persistent volume (`/pv/image.jpg`, see `../volumes`) and kept for 10 minutes (`IMAGE_MAX_AGE_SECONDS`). After that, it is served one more time while a new one is downloaded for the next request.

The todos are stored by "Todo backend" (see `../todo-backend`). The browser loads and creates them through `/todos`, which the Ingress sends to that service.

The "Shut down the container" button on the page stops the container, to test that the cached picture survives a restart.

## Configuration

Everything is passed as environment variables. They are all required, the app doesn't start if one is missing.

| Variable | Description | Defined in |
| --- | --- | --- |
| `HOST`, `PORT` | Address the server listens on | `manifests/deployment.yaml` |
| `IMAGE_DIR` | Where the picture is cached | `manifests/deployment.yaml` |
| `IMAGE_URL` | Where the picture is downloaded from | `manifests/configmap.yaml` |
| `IMAGE_MAX_AGE_SECONDS` | How long the picture is kept | `manifests/configmap.yaml` |
| `IMAGE_FETCH_TIMEOUT_SECONDS` | Timeout of the download | `manifests/configmap.yaml` |
| `TODOS_URL` | Where the browser finds the todos, same as the path in `manifests/ingress.yaml` | `manifests/configmap.yaml` |
| `TODO_MAX_LENGTH` | Maximum characters of a todo | `../todo-backend/manifests/configmap.yaml` |

After changing a ConfigMap, restart the pods that use it:

```
kubectl rollout restart deployment/the-project -n project
```

## How to deploy

It runs in the `project` namespace, deploy that first (see `../namespaces`).

Then deploy the volume (see `../volumes`), and "Todo backend" too (see `../todo-backend`).

```
docker build -t uni-helsinki-kubernetes-the-project .

k3d image import uni-helsinki-kubernetes-the-project

kubectl apply -f manifests
```

## How to access

### Ingress

The Ingress is served by k3d's load balancer, so the cluster must be created with port 80 mapped:

```
k3d cluster create --port 8082:30080@agent:0 -p 8081:80@loadbalancer --agents 2
```

The "Log output" Ingress also uses `/`, so remove it first so they don't interfere:

```
kubectl delete ingress log-output-ingress -n exercises
```

Then open http://localhost:8081 in a browser.

### Port forward

```
kubectl port-forward deployment/the-project 3003:8080 -n project
```

Then open http://localhost:3003 in a browser. This skips the Ingress, so the todos don't work here.
