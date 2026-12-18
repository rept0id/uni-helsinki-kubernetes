# ping-pong

- `GET /pingpong`: responds with `pong N`, where N counts the requests.
- `GET /pings`: responds with the number of pongs so far, without increasing it. "Log output" calls it inside the cluster, through `ping-pong-svc`.

The count is saved in a Postgres database, so it survives restarts. Postgres runs as a StatefulSet with one replica (`manifests/postgres-statefulset.yaml`) and its own volume. The app waits for it on startup, and responds with status 503 if it can't be reached later.

`/pingpong` is exposed through the "Log output" Ingress (`../log-output/manifests/ingress.yaml`), while `/pings` is only reachable inside the cluster.

## How to deploy

It runs in the `exercises` namespace, deploy that first (see `../namespaces`).

Create the database password. It is kept out of git, so this is done once per cluster:

```
kubectl create secret generic ping-pong-postgres-secret -n exercises --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 16)"
```

Then:

```
docker build -t uni-helsinki-kubernetes-ping-pong .

k3d image import uni-helsinki-kubernetes-ping-pong

kubectl apply -f manifests
```

## How to access

Open http://localhost:8081/pingpong in a browser.

## How to check the database

Wait until it is ready:

```
kubectl rollout status statefulset/ping-pong-postgres -n exercises
```

Connect to it from a stand-alone pod, which is removed on exit:

```
PASSWORD=$(kubectl get secret ping-pong-postgres-secret -n exercises -o jsonpath='{.data.POSTGRES_PASSWORD}' | base64 -d)

kubectl run psql-debug -it --rm --restart=Never --image=postgres:17 -n exercises -- psql "postgres://pingpong:$PASSWORD@ping-pong-postgres-svc:5432/pingpong"
```

Then `SELECT * FROM counter;` shows the saved count.
