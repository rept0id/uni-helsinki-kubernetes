# todo-reminder

A CronJob that creates a new todo every hour, `Read <URL>`, where the URL is a random Wikipedia article.

It asks https://en.wikipedia.org/wiki/Special:Random for an article, reads the URL from the `Location` header of the redirect, and sends the todo to "Todo backend" (see `../todo-backend`). If something fails, such as a URL too long for a todo, the job is retried with another article.

There is no image to build, it is a small script in `manifests/cronjob.yaml` that runs in the `curlimages/curl` image.

## How to deploy

It runs in the `project` namespace, deploy that first (see `../namespaces`), and "Todo backend" too.

```
kubectl apply -f manifests
```

## How to test

Run it now, without waiting for the next hour:

```
kubectl create job todo-reminder-test --from=cronjob/todo-reminder -n project

kubectl logs -f job/todo-reminder-test -n project

kubectl delete job todo-reminder-test -n project
```
