# volumes

Persistent storage for the applications. Kept apart from the apps, since volumes are usually managed by cluster administrators.

The volume is a local folder on the node `k3d-k3s-default-agent-0`, so pods using it run on that node.

| Volume | Claim | Folder on the node | Used by |
| --- | --- | --- | --- |
| `project-persistent-volume.yaml` (`project-pv`) | `project-persistent-volume-claim.yaml` (`project-claim`) | `/tmp/kube-project` | "The project" caches its image |

The claim is in the `project` namespace, since pods can only use claims of their own namespace. The volume itself doesn't belong to any namespace.

## How to deploy

Deploy the namespaces first (see `../namespaces`).

The folder must also exist on the node:

```
docker exec k3d-k3s-default-agent-0 mkdir -p /tmp/kube-project

kubectl apply -f .
```

Deploy this before the apps that use the claim.

If the claim was deleted and the new one stays `Pending`, the volume is still reserved for the old claim. Recreate the volume (the files in the folder are kept):

```
kubectl delete pv project-pv

kubectl apply -f .
```
