# log-output

## How to deploy

```
docker build -t uni-helsinki-kubernetes-log-output .

k3d image import uni-helsinki-kubernetes-log-output

kubectl apply -f manifests
```
