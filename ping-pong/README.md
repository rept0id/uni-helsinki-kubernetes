# ping-pong

Responds to `GET /pingpong` with `pong N`, where N counts the requests (kept in memory).

It is exposed through the "Log output" Ingress (`../log-output/manifests/ingress.yaml`), on the `/pingpong` path.

## How to deploy

```
docker build -t uni-helsinki-kubernetes-ping-pong .

k3d image import uni-helsinki-kubernetes-ping-pong

kubectl apply -f manifests
```

## How to access

Open http://localhost:8081/pingpong in a browser.
