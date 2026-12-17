# portal-service

The homelab portal's own data: each person's preferences and the issues they report.

## Using portal-service

```bash
make install
make migrate
make run
```

Configure it through `.env` (see `.env.example`) and `config/<APP_ENV>/`. The API answers on `<host>:8005`, or under `/api/portal` behind the portal's ingress, and needs a Keycloak access token with the `app:portal` role.

| Route | What it does |
|---|---|
| `GET /v1/me/preferences` | your preferences, or the defaults |
| `PATCH /v1/me/preferences` | changes only the fields sent; `null` resets one |
| `POST /v1/issues` | reports an issue (multipart, optional screenshot) |
| `GET /v1/issues` | your issues, or every issue for `homelab-admins` |
| `GET /v1/issues/{id}/screenshot` | the screenshot of an issue you may see |
| `PATCH /v1/issues/{id}` | sets the status (`homelab-admins`) |

The issue routes also need the `app:issues` role.

## Working on portal-service

```text
src/bootstrap/     configuration · di · container · FastAPI routes
src/preferences/   domain · application · adapter (PostgreSQL)
src/issues/        domain · application · adapter (PostgreSQL)
```

The plugins never import each other; `.importlinter` enforces it. Run every check with `make check`.
