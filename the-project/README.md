# the-project

## How to deploy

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
kubectl delete ingress log-output-ingress
```

Then open http://localhost:8081 in a browser.

### Port forward

```
kubectl port-forward deployment/the-project 3003:8080
```

Then open http://localhost:3003 in a browser.
