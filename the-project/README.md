# the-project

## How to deploy

```
docker build -t uni-helsinki-kubernetes-the-project .

k3d image import uni-helsinki-kubernetes-the-project

kubectl apply -f manifests
```

## How to access

```
kubectl port-forward deployment/the-project 3003:8080
```

Then open http://localhost:3003 in a browser.
