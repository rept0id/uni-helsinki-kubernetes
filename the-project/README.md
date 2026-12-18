# the-project

Shows a random picture from [Lorem Picsum](https://picsum.photos). The picture is cached in a persistent volume (`/pv/image.jpg`, see `../volumes`) and kept for 10 minutes. After that, it is served one more time while a new one is downloaded for the next request.

The todos are stored by "Todo backend" (see `../todo-backend`). The browser loads and creates them through `/todos`, which the Ingress sends to that service.

The "Shut down the container" button on the page stops the container, to test that the cached picture survives a restart.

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
