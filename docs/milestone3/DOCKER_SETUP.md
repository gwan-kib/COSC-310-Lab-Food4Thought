# M3 Docker setup

Food4Thought runs as two services: Nginx serves the existing static frontend at `/app/` and proxies the existing API, Swagger UI, OpenAPI schema and demo-account endpoint to FastAPI. Both use the same browser origin; no CORS changes, Node build, external service, or private environment variables are needed.

## Run prebuilt images (evaluator)

Install Docker with Compose v2. Put `compose.yaml` in a new directory, with no repository checkout required. The release packaging task must supply the two matching image tags or image archives. For archives, use `docker load -i <archive.tar>` for each image first. For #166, the submitted image archives must load with tags matching the shipped Compose defaults exactly (currently `food4thought-backend:m3-dev` and `food4thought-frontend:m3-dev`); evaluators must not need to edit configuration.

Developers may optionally override `FOOD4THOUGHT_BACKEND_IMAGE` and `FOOD4THOUGHT_FRONTEND_IMAGE` (for example in a `.env` beside Compose). The optional `FOOD4THOUGHT_PORT` defaults to 8080. No passwords need to be supplied.

```sh
docker compose config
docker compose up -d --wait --no-build
```

Open **http://127.0.0.1:8080/app/** for the sign-in page. Nginx serves the account page directly at this URL; #170 aligns the non-Docker entry and adds session-aware navigation. Use the same host and port throughout a browser session.

Other entry points:

| URL path | Purpose |
| --- | --- |
| `/app/` | Default sign-in entry |
| `/app/index.html` | Browse restaurants |
| `/app/account.html` | Shared sign-in and customer account |
| `/app/staff-sign-in.html` | Staff sign-in |
| `/health` | API liveness |
| `/docs` | Swagger UI |
| `/openapi.json` | API schema |

Select a demo preset, then **Sign in**. The customer opens their profile, the manager opens Cedar Bowl's editor, and the administrator opens Create restaurant.

## Build from source (developer)

From the repository root, with Docker running:

```sh
docker build -f docs/milestone3/backend.Dockerfile -t food4thought-backend:m3-dev .
docker build -f docs/milestone3/frontend.Dockerfile -t food4thought-frontend:m3-dev .
docker compose -f docs/milestone3/compose.yaml up -d --wait --no-build
```

The Dockerfiles package pinned Python dependencies and static assets. The backend retains the existing FastAPI static mount for compatibility, although Nginx serves the browser assets. Both images must be built from the same revision. Base image tags select Python 3.12 and Nginx 1.28; for final release reproducibility, distribute the exact built images.

## Data and reset

The backend runs the existing demo bootstrap from #141 in `/demo-data`, a writable named volume. First start copies only the committed restaurant fixture, initializes empty customer/staff/session/cart/order stores, and provisions the three demo roles with generated passwords saved inside that volume. Presets retrieve those credentials through the local-only demo endpoint; no passwords or mutable stores are copied into either image. The backend uses one worker; only the frontend is published, bound to loopback. This is a local evaluation/demo setup, not a production deployment.

`docker compose down` stops/removes containers but retains the volume. Reopening with `docker compose up -d --wait --no-build` reuses its contents. To reset **only this Compose project's demo data**, run `docker compose down -v` and start again. This deletes all changes made in that project's demo volume; never run it against a project whose data you want to keep. Use a separate project name (`-p`) for independent demonstrations. Expanded scenario fixtures and evaluator walkthroughs belong to #162.

## Smoke verification

Use a fresh disposable project/volume, not your everyday demo data. The evaluator deployment itself needs only Docker; the optional automated smoke checker uses Python and Playwright on the testing machine (install `requirements-dev.txt` and Chromium as in the repository setup guide).

```sh
docker compose -p f4t-smoke -f docs/milestone3/compose.yaml up -d --wait --no-build
python docs/milestone3/docker_smoke.py
docker compose -p f4t-smoke -f docs/milestone3/compose.yaml down
docker compose -p f4t-smoke -f docs/milestone3/compose.yaml up -d --wait --no-build
python docs/milestone3/docker_smoke.py --verify-persistence
docker compose -p f4t-smoke -f docs/milestone3/compose.yaml down -v
```

The smoke script uses new browser contexts, checks health/docs/schema and menu access, checks the default `/app/` sign-in form and signs in through the actual proxy with each demo preset, saves a customer profile, edits the assigned restaurant as manager, and creates a restaurant as administrator. It checks that the customer can open the restaurant catalog from the account page and that legacy restaurant links still work. It then verifies the writes survive container recreation. CI also verifies pytest collection with base dependencies only and replaces the backend three times at different Docker network IPs while keeping the frontend running, checking that public API health recovers and stays healthy after the DNS cache expires. Nginx resolves the backend service name at request time through Docker DNS, with a five-second cache; a short interruption during replacement is expected. Stop any other Compose instance on port 8080 first, or set the port and pass the same `--url` to the checker. These checks do not replace the five M3 scenario tests in #162/#163.

Verification status: container execution and browser smoke results must be confirmed by CI or a Docker-capable reviewer before #161 is closed.
