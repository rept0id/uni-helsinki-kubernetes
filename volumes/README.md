# volumes

Storage shared by the "Ping-pong" and "Log output" applications. Kept apart from the apps, since volumes are usually managed by cluster administrators.

- `persistentvolume.yaml`: a 1Gi local volume at `/tmp/kube` on the node `k3d-k3s-default-agent-0`.
- `persistentvolumeclaim.yaml`: `shared-claim`, which the deployments mount.

## How to deploy

The folder must exist on the node first:

```
docker exec k3d-k3s-default-agent-0 mkdir -p /tmp/kube

kubectl apply -f .
```

Deploy this before the apps that use the claim.
