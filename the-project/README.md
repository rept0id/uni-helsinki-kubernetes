# the-project

## How to deploy

```
docker build -t uni-helsinki-kubernetes-the-project .

k3d image import uni-helsinki-kubernetes-the-project

kubectl apply -f manifests
```

## How to access

### NodePort Service

The cluster must expose the node port (30080) to the host. With k3d this is set when the cluster is created:

```
k3d cluster delete
k3d cluster create --port 8082:30080@agent:0 -p 8081:80@loadbalancer --agents 2
```

Then (re-import the image and) deploy as above, and open http://localhost:8082 in a browser.

### Port forward

```
kubectl port-forward deployment/the-project 3003:8080
```

Then open http://localhost:3003 in a browser.
