# log-output

One pod, two containers sharing an `emptyDir` volume mounted at `/shared`:

- `writer/`: generates a random string on startup and appends a line with the timestamp and the random string to `/shared/log.txt` every 5 seconds.
- `reader/`: on `GET /status` (and `/`) serves the content of `information.txt` and the `MESSAGE` environment variable (see "Configuration"), the last line of `/shared/log.txt` and the ping-pong count, which it gets from the "Ping-pong" application over HTTP (`PINGS_URL`, `http://ping-pong-svc:3456/pings`). If "Ping-pong" can't be reached, the count is shown as `unavailable`.

## Configuration

The ConfigMap `log-output-config` (`manifests/configmap.yaml`) defines:

- `information.txt`: mounted as a file in `/config`.
- `MESSAGE`: set as an environment variable.

Environment variables are only read when a container starts, so restart the pod after changing `MESSAGE`:

```
kubectl apply -f manifests
kubectl rollout restart deployment/log-output-deployment -n exercises
```

## How to deploy

Both apps run in the `exercises` namespace, deploy that first (see `../namespaces`).

Deploy "Ping-pong" too (see `../ping-pong`), the count comes from it.

```
docker build -t uni-helsinki-kubernetes-log-output-writer writer
docker build -t uni-helsinki-kubernetes-log-output-reader reader

k3d image import uni-helsinki-kubernetes-log-output-writer uni-helsinki-kubernetes-log-output-reader

kubectl apply -f manifests
```

## How to access

The Ingress is served by k3d's load balancer, so the cluster must be created with port 80 mapped:

```
k3d cluster create --port 8082:30080@agent:0 -p 8081:80@loadbalancer --agents 2
```

Then open http://localhost:8081/status in a browser.

Logs of each container:

```
kubectl logs -f deployment/log-output-deployment -c log-output-writer -n exercises
kubectl logs -f deployment/log-output-deployment -c log-output-reader -n exercises
```
