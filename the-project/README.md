# the-project

## How to deploy

```
docker build -t uni-helsinki-kubernetes-the-project .

k3d image import uni-helsinki-kubernetes-the-project

kubectl apply -f manifests
```
