---
name: container-craft
description: >
  Audits and fixes Dockerfiles, Compose files and .dockerignore files for
  build correctness, image size, container security and Compose behavior. It
  checks every change with a real build and, for Compose, a real start with
  health checks.
license: MIT
metadata:
  author: KilimcininKorOglu
  version: "1.0.0"
  category: devops
argument-hint: "[scan | fix] [path]"
---

# Container craft

Audits and repairs the container setup of one project: every Dockerfile, every Compose file and the `.dockerignore`.

Modes:

- `scan` reads the setup and reports problems. It changes nothing. It is the default.
- `fix` applies the findings of `scan`, then proves the result with a build and a start.

`path` is the project directory. The default is the current directory.

## Rules

- A Dockerfile must build with the classic builder: `DOCKER_BUILDKIT=0 docker build .`. Do not use `RUN --mount`, `COPY --link`, `COPY --chmod`, heredoc `RUN <<EOF` or a `# syntax=` line. A Dockerfile that builds with the classic builder also builds with BuildKit.
- Use a minimal base image: `-alpine`, `-slim` or distroless. Pin the exact tag you ship.
- Copy the dependency manifests and install dependencies in their own layer before you copy the source.
- Run as a non-root user.
- Start the whole stack with one command: `docker compose up -d --build`. Do not split it into a build step and an up step.
- Every Compose file has a top-level `name:`. Without it Compose takes the project name from the directory name, so a moved directory changes container, network and volume names.
- Never write the obsolete top-level `version:` key. Compose prints `the attribute 'version' is obsolete` and ignores it.
- Publish a host port only for a service the user opens from the host. Keep databases, caches and internal services on the Compose network without `ports:`.
- Never put a secret in an image layer, an `ARG`, an `ENV` or a `COPY`. Give it to the container at run time (see Secrets).
- Every project has a `.dockerignore`.
- Ask the user before you start containers on a remote or shared Docker host, and before you run `docker system prune`, `docker volume rm` or `docker compose down -v` against a stack the user did not ask you to remove.

## Detect

Run these commands from the project directory. None of them truncates its output.

```bash
docker --version
docker compose version
find . -type f \( -name 'Dockerfile*' -o -name '*.dockerfile' -o -name '*compose*.yml' -o -name '*compose*.yaml' -o -name '.dockerignore' \) -not -path '*/node_modules/*' -not -path './.git/*'
docker compose -f <file> config -q
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
```

Group the `find` parentheses exactly as shown. Without them `-type f` applies only to the last `-name`, and a directory called `x-compose.yml` is listed as a file.

## Mode: scan

Read every file the detection found. Check each item below and report each finding with the file and line, why it fails, and the change.

**Dockerfile**

- BuildKit-only syntax from the Rules.
- No tag, `latest` or a full-size image where an alpine, slim or distroless variant exists.
- `COPY . .` before the dependency install.
- No `USER` instruction, so the process runs as root.
- A `HEALTHCHECK` that calls a tool the image does not contain. The `node` alpine images have `wget` and no `curl`, the `node` slim images have neither, and distroless images have no shell at all. Use `wget` on alpine and the runtime's own binary elsewhere.
- A secret or key file reaches the image through `ARG`, `ENV` or `COPY`.
- Package manager caches left in the layer that created them.
- `ADD` for a local file. Use `COPY`.

**Compose**

- A missing `name:` or an obsolete `version:`.
- `secrets:` entries with `external: true`. Outside Swarm, `docker compose up` stops with `unsupported external secret`. Use `file:` secrets.
- A healthcheck that interpolates a host variable, such as `pg_isready -U ${POSTGRES_USER}` while the container reads `POSTGRES_USER_FILE`. Compose fills it from the host environment, prints `variable is not set` and passes a blank user. Escape the dollar sign (`$$`) so the container shell reads the value.
- `depends_on` without `condition: service_healthy` for a service that must be ready first.
- Host `ports:` on a database or other internal service.
- Swarm-only `deploy` keys: `mode`, `labels`, `update_config`, `rollback_config`, `endpoint_mode` and `placement`. Plain `docker compose` ignores them. It applies `deploy.resources.limits` and the memory `reservations`; it does not apply the CPU `reservations`. Prefer `restart:` over `deploy.restart_policy`; both produce the same restart policy.
- A floating tag such as `latest` on a database image.
- A service with no healthcheck that other services depend on.

**.dockerignore**

- Missing, or missing `.git`, `node_modules`, build output, `.env` and `.env.*`, key files and the secrets directory. Keep `!.env.example` last, because the last matching rule wins.

End the report with the list of what you did not check.

## Mode: fix

1. Run `scan` and keep its findings.
2. Change only what a finding names. Keep service names, ports and the behavior of the application.
3. Prove it in this order:
   1. `DOCKER_BUILDKIT=0 docker build --no-cache -t <project>-scan --target <stage> .` for each stage you changed.
   2. `docker compose -f <file> config -q` for each Compose file.
   3. For Compose, start it under a throwaway project name: `docker compose -p <project>-scan -f <file> up -d --build --wait --wait-timeout 120`. Publish no host port for the test. Read `docker compose -p <project>-scan ps`: every service with a healthcheck must be `healthy`.
   4. Remove everything the test created in the same step: `docker compose -p <project>-scan -f <file> down -v --rmi local`, then `docker rmi <project>-scan`. The `-p` name keeps `down -v` away from the user's own volumes.
4. List the findings you did not fix and the reason. State what you did not run, for example "containers were not started on the remote host".

## Reference: multi-stage Dockerfile

Pass the Node major as a build argument. `ARG` before the first `FROM` is visible to every `FROM` line. The `runtime` stage runs as the built-in `node` user. The `distroless` stage runs as the `nonroot` user and checks health with the Node binary, because the image has no shell.

```dockerfile
ARG NODE_MAJOR

FROM node:${NODE_MAJOR}-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev && npm cache clean --force

FROM node:${NODE_MAJOR}-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:${NODE_MAJOR}-alpine AS runtime
WORKDIR /app
COPY --from=deps --chown=node:node /app/node_modules ./node_modules
COPY --from=build --chown=node:node /app/dist ./dist
COPY --chown=node:node package.json ./
USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD wget -q -O /dev/null http://127.0.0.1:3000/health || exit 1
CMD ["node", "dist/index.js"]

FROM gcr.io/distroless/nodejs${NODE_MAJOR}-debian13:nonroot AS distroless
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY --from=build /app/dist ./dist
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD ["/nodejs/bin/node", "-e", "require('http').get('http://127.0.0.1:3000/health', (r) => process.exit(r.statusCode === 200 ? 0 : 1)).on('error', () => process.exit(1))"]
CMD ["dist/index.js"]
```

Build one stage with `DOCKER_BUILDKIT=0 docker build --build-arg NODE_MAJOR=<major> --target runtime .`. Use `127.0.0.1` in health checks: `localhost` may resolve to an IPv6 address the server does not listen on.

## Reference: Compose

Both variables use the `:?` form, so Compose stops with a clear message when one is missing. The `backend` network is `internal`, so the database cannot reach the internet. The application container runs with a read-only root file system, no capabilities and `no-new-privileges`.

```yaml
name: myapp

services:
  app:
    build:
      context: .
      target: runtime
      args:
        NODE_MAJOR: ${NODE_MAJOR:?set NODE_MAJOR}
    depends_on:
      db:
        condition: service_healthy
    networks:
      - frontend
      - backend
    restart: on-failure:3
    read_only: true
    cap_drop:
      - ALL
    security_opt:
      - no-new-privileges:true
    tmpfs:
      - /tmp
    healthcheck:
      test: ["CMD", "wget", "-q", "-O", "/dev/null", "http://127.0.0.1:3000/health"]
      interval: 30s
      timeout: 5s
      retries: 3
      start_period: 10s
    deploy:
      resources:
        limits:
          cpus: "0.5"
          memory: 512M
        reservations:
          memory: 256M

  db:
    image: postgres:${POSTGRES_MAJOR:?set POSTGRES_MAJOR}-alpine
    environment:
      POSTGRES_DB_FILE: /run/secrets/db_name
      POSTGRES_USER_FILE: /run/secrets/db_user
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets:
      - db_name
      - db_user
      - db_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - backend
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U \"$$(cat /run/secrets/db_user)\" -d \"$$(cat /run/secrets/db_name)\""]
      interval: 10s
      timeout: 5s
      retries: 5
      # Covers a crash recovery that replays the WAL up to max_wal_size.
      start_period: 300s
    # The shutdown checkpoint needs longer than the 10 s default before SIGKILL.
    stop_grace_period: 120s

networks:
  frontend:
  backend:
    internal: true

volumes:
  postgres_data:

secrets:
  db_name:
    file: ./secrets/db_name.txt
  db_user:
    file: ./secrets/db_user.txt
  db_password:
    file: ./secrets/db_password.txt
```

## Secrets

- Build time: nothing secret. The classic builder has no secret mount, and an `ARG` or `ENV` stays readable in the image history. Fetch private dependencies in a build stage that you never ship, or restructure so the image needs no secret.
- Run time: use a Compose `secrets:` entry with `file:` and a `_FILE` variable when the image supports it, as the example does for Postgres. Otherwise pass the value from an environment file that `.gitignore` and `.dockerignore` both exclude.
- Commit a `*.example` file with placeholder values. Never commit the real file.

## .dockerignore

```
.git
node_modules
dist
secrets
compose*.yml
compose*.yaml
.env
.env.*
!.env.example
```

Adapt it: add the project's build output, logs, test fixtures and editor files.

## Known limits

- `docker buildx build --platform a,b` fails on the default `docker` driver: `Multi-platform build is not supported for the docker driver`. A multi-architecture build needs another builder driver or the containerd image store. This skill does not verify a multi-architecture build.
- `docker scout` and `hadolint` are optional. Run them when they are installed, and say so when they are not. This skill does not depend on either.
