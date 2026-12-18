# namespaces

| Namespace | Used by |
| --- | --- |
| `exercises` | The applications of the exercises: "Log output" and "Ping-pong" |
| `project` | "The project", "Todo backend" and the claim of their volume (see `../volumes`) |

## How to deploy

```
kubectl apply -f .
```

Deploy this before the volumes and the apps that use the namespaces.
