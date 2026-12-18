# ping-pong

- `GET /pingpong`: responds with `pong N`, where N counts the requests.
- `GET /pings`: responds with the number of pongs so far, without increasing it. "Log output" calls it inside the cluster, through `ping-pong-svc`.

The count is kept in memory, so it starts over when the pod restarts.

`/pingpong` is exposed through the "Log output" Ingress (`../log-output/manifests/ingress.yaml`), while `/pings` is only reachable inside the cluster.

## How to deploy

It runs in the `exercises` namespace, deploy that first (see `../namespaces`).

```
docker build -t uni-helsinki-kubernetes-ping-pong .

k3d image import uni-helsinki-kubernetes-ping-pong

kubectl apply -f manifests
```

## How to access

Open http://localhost:8081/pingpong in a browser.
