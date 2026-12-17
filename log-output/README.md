# log-output

## How to deploy

```
docker build -t uni-helsinki-kubernetes-log-output .

k3d image import uni-helsinki-kubernetes-log-output

kubectl apply -f manifests
```

## How to access

The Ingress is served by k3d's load balancer, so the cluster must be created with port 80 mapped:

```
k3d cluster create --port 8082:30080@agent:0 -p 8081:80@loadbalancer --agents 2
```

Then open http://localhost:8081/status in a browser.
