# volumes

Persistent storage for the applications. Kept apart from the apps, since volumes are usually managed by cluster administrators.

Both volumes are local folders on the node `k3d-k3s-default-agent-0`, so pods using them run on that node.

| Volume | Claim | Folder on the node | Used by |
| --- | --- | --- | --- |
| `persistentvolume.yaml` (`shared-pv`) | `persistentvolumeclaim.yaml` (`shared-claim`) | `/tmp/kube` | "Ping-pong" writes its count, "Log output" reads it |
| `project-persistentvolume.yaml` (`project-pv`) | `project-persistentvolumeclaim.yaml` (`project-claim`) | `/tmp/kube-project` | "The project" caches its image |

## How to deploy

The folders must exist on the node first:

```
docker exec k3d-k3s-default-agent-0 mkdir -p /tmp/kube /tmp/kube-project

kubectl apply -f .
```

Deploy this before the apps that use the claims.
