# portal-service

The homelab portal's own data: each person's preferences and the issues they report from homelab-ui.

- [Using portal-service](#using-portal-service): run it, call it, configure it, what to expect.
- [Working on portal-service](#working-on-portal-service): how it is built, where things live, how to extend, test and release it.

## Using portal-service

### What it does

```text
 homelab-ui ──► https://homelab.<tailnet>/api/portal/v1/…  ──► portal-service ──► PostgreSQL portal_service
                Bearer token: app:portal                         preferences plugin    schema preferences
                (issue routes also app:issues)                   issues plugin         schema issues
```

### Run it

Requirements: Python 3.14, [uv](https://docs.astral.sh/uv/) and a PostgreSQL database.

1. Install:

   ```bash
   make install
   ```

2. Configure: copy `.env.example` to `.env` and fill in the database and Keycloak values.
3. Create the schemas:

   ```bash
   make migrate
   ```

   ```bash
   uv run pycraftcore-migrate migrations
   ```

4. Start the API on `127.0.0.1:8005`:

   ```bash
   make run
   ```

In the homelab the app chart runs the migrations before each version starts.

### Call it

Every `/v1` route needs a Keycloak access token for the audience `homelab-api` with the realm role `app:portal`. The issue routes also need `ISSUES_ROLE`, `app:issues` in the homelab. "You" are the token's `preferred_username`, or its subject without one.

| Route | Does |
|---|---|
| `GET /v1/me/preferences` | your preferences, or the defaults |
| `PATCH /v1/me/preferences` | changes only the fields sent; `null` resets one |
| `POST /v1/issues` | reports an issue: a multipart form with `title`, `description`, `page_path`, `user_agent` and an optional `screenshot` |
| `GET /v1/issues` | your issues, or every issue for a member of `ADMIN_GROUP` |
| `GET /v1/issues/{id}/screenshot` | the screenshot of an issue you may see |
| `PATCH /v1/issues/{id}` | sets the status to `open`, `fixed` or `wont_fix`; only for `ADMIN_GROUP` |
| `GET /actuator/health`, `GET /actuator/info` | health, name and version |

### Configure

| Setting | Means |
|---|---|
| `APP_ENV` | the folder of `config/` to read: `debug` locally, `deploy` in the homelab, where the image copies `config/debug` to `config/deploy` |
| `APP_ROOT_PATH` | the path prefix in front of the app, `/api/portal` in the homelab |
| `OIDC_ISSUER`, `OIDC_JWKS_URL`, `OIDC_AUDIENCE`, `APP_REQUIRED_ROLE` | who signs the tokens, the audience they must carry (default `homelab-api`) and the realm role every route needs |
| `ISSUES_ROLE` | the extra realm role of the issue routes (default `app:issues`) |
| `ADMIN_GROUP` | the Keycloak group that sees every issue and sets statuses (default `homelab-admins`) |
| `DATABASE_HOST`, `DATABASE_PORT`, `DATABASE_NAME`, `DATABASE_USER`, `DATABASE_PASSWORD`, `DATABASE_URL` | the PostgreSQL connection; the homelab gives them from the Secret `portal-service-postgres` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | where traces go; empty sends none |

### What to expect

- **Preferences.** One row per person: `theme`, `cast`, `center_style`, `assistant_agent`, `assistant_model` and `auto_approve`. A choice is a short lowercase name; a model is up to 128 characters. An unknown field is refused with `422`.
- **Issues.** A title of up to 200 characters, a description of up to 4000, the page and the browser it came from. A screenshot is a PNG, JPEG or WebP of 2 MB or less, stored with the issue.
- **Access.** Anyone with the roles sees only their own issues; an admin sees and closes all of them. Someone else's issue, a missing `app:issues` and a status change by a non-admin answer `403`; an unknown issue answers `404`.

## Working on portal-service

### How it is built

```text
 src/bootstrap/    configuration · di · container · FastAPI routes (token identity, routers, schemas)
        │ wires
        ▼
 src/preferences/  domain (Preferences, PreferencesChange) · application (use cases, ports) · adapter (PostgreSQL)
 src/issues/       domain (Issue, IssueAccess, Requester) · application (use cases, ports) · adapter (PostgreSQL)
```

Each plugin owns its schema and never imports the other. The import-linter contracts in `.importlinter` enforce it, run by `make imports`, `make check`, pre-commit and CI.

### Layout

```text
src/bootstrap/             configuration/ di/ container/ constant/ application/fastapi/
src/preferences/           domain/ application/ adapter/
src/issues/                domain/ application/ adapter/
config/                    root.yml and debug/
migrations/                001_create_preferences_schema.sql, 002_create_issues_schema.sql …
devops/docker/Dockerfile   the image
devops/helm/values.yml     the app's values for the app chart: port, env, migrations
tests/                     mirrors src/, plus shared support/
```

### Extend it

**Add a preference**

1. Add its name to `CHOICE_NAMES` and its field to `Preferences` in `src/preferences/domain/model/preferences.py`.
2. Add a migration with its column, such as `migrations/003_<what>.sql`.
3. Map it in the PostgreSQL adapter and the route schemas.
4. Add tests next to the modules you changed.

**Add a plugin**

1. Create `src/<plugin>/` with `domain`, `application` and `adapter`, and its schema in a new migration.
2. Add its DI module in `src/bootstrap/di/` and its router in `src/bootstrap/application/fastapi/`.
3. Add a contract in `.importlinter` that keeps it apart from the other plugins.

### Test

```bash
make check
```

```bash
make lint && make imports && make typecheck && make test
```

### Release

1. Bump `version` in `pyproject.toml`, then `make lock`.
2. Merge develop into main, then tag main:

   ```bash
   git fetch origin && git tag vX.Y.Z origin/main && git push origin vX.Y.Z
   ```

3. CI builds, scans and signs the image and the chart on GHCR, then starts homelab-infra's promote workflow, which deploys the version.

A `vX.Y.Z-snapshot.N` tag on develop publishes a snapshot without deploying it.
