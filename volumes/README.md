# volumes

Persistent storage for the applications. Kept apart from the apps, since volumes are usually managed by cluster administrators.

The volume is a local folder on the node `k3d-k3s-default-agent-0`, so pods using it run on that node.

| Volume | Claim | Folder on the node | Used by |
| --- | --- | --- | --- |
| `project-persistentvolume.yaml` (`project-pv`) | `project-persistent-volume-claim.yaml` (`project-claim`) | `/tmp/kube-project` | "The project" caches its image |

## How to deploy

The folder must exist on the node first:

```
docker exec k3d-k3s-default-agent-0 mkdir -p /tmp/kube-project

kubectl apply -f .
```

Deploy this before the apps that use the claim.
