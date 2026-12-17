# log-output

One pod, two containers sharing an `emptyDir` volume mounted at `/shared`:

- `writer/`: generates a random string on startup and appends a line with the timestamp and the random string to `/shared/log.txt` every 5 seconds.
- `reader/`: serves the contents of `/shared/log.txt` on `GET /status` (and `/`).

## How to deploy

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
kubectl logs -f deployment/log-output-deployment -c log-output-writer
kubectl logs -f deployment/log-output-deployment -c log-output-reader
```
