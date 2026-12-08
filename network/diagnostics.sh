#!/bin/sh
set -eu
pwd
ls
docker compose ps
docker compose logs --tail=10 consumer
docker compose exec -T fastapi sh -c 'mkdir -p /tmp/workshop-check && cd /tmp/workshop-check && echo ready > a && cp a b && mv b c && cat c && grep ready c && rm a c && env | grep "^PYTHON_VERSION="'
ps
curl -fsS http://localhost:8000/health
