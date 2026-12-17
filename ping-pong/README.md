# ping-pong

Responds to `GET /pingpong` with `pong N`, where N counts the requests. The count is saved to `/pv/pingpong.txt` on the shared persistent volume (see `../volumes`), so "Log output" can show it and it survives restarts.

It is exposed through the "Log output" Ingress (`../log-output/manifests/ingress.yaml`), on the `/pingpong` path.

## How to deploy

Deploy the shared volume first (see `../volumes`).

```
docker build -t uni-helsinki-kubernetes-ping-pong .

k3d image import uni-helsinki-kubernetes-ping-pong

kubectl apply -f manifests
```

## How to access

Open http://localhost:8081/pingpong in a browser.
