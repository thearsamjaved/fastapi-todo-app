# To-do API

FastAPI backend with PostgreSQL or Azure SQL Database, used by the Cloudpath React app.

## Environment variables

| Name | Required | Purpose |
| --- | --- | --- |
| `JWT_SECRET` | Yes | Signs login tokens. Generate one with `openssl rand -hex 32`. |
| `DB_TYPE` | No | `postgresql` (default) or `mssql` for Azure SQL Database or SQL Server |
| `DB_HOST` | Yes* | Database server. `localhost` when PostgreSQL is on the same machine |
| `DB_NAME` | Yes* | Database name |
| `DB_USER` | Yes* | Database username |
| `DB_PASSWORD` | Yes* | Database password, entered as is |
| `DB_PORT` | No | Defaults to `5432` for PostgreSQL and `1433` for SQL Server |
| `DB_SSLMODE` | No | Not needed for `localhost`. Use `require` for a remote database |
| `DATABASE_URL` | No | `postgresql://user:password@host:5432/database` |

\* Not needed if `DATABASE_URL` is set. Any `DB_*` value that is set replaces that part of the URL.

The app stops at startup and names the variable if a required one is missing.

## Azure SQL Database

Set `DB_TYPE=mssql`, use the server name ending in `.database.windows.net` as `DB_HOST`, and a SQL login as `DB_USER` and `DB_PASSWORD`. The connection is always encrypted and the server's certificate is checked. No system packages are needed: the `mssql-python` driver includes its own.

With a private endpoint, keep `DB_HOST` as the normal `.database.windows.net` name. The private DNS zone points it to the private IP, and the certificate matches that name.

## Run locally

```sh
uv sync
cp .env.example .env   # then fill it in
uv run uvicorn todo_app.main:app --reload --port 8000
```

Run the tests with `uv run pytest`. They store data in SQLite, but importing the app still connects to the configured database.

## Database migrations

The app creates missing tables when it starts. On a new database, start the app once, then run `uv run alembic stamp head` so Alembic does not try to add columns that already exist.

## Deploy to an Ubuntu VM

PostgreSQL, the API and Caddy all run on one VM. The React app on App Service calls it over HTTPS:

```
Browser -> App Service (React) -> https://VM (Caddy) -> 127.0.0.1:8000 (API) -> localhost:5432 (PostgreSQL)
```

**1. Azure portal**

- On the VM's public IP address, set a **DNS name label**. The VM is then reachable at `YOUR-NAME.YOUR-REGION.cloudapp.azure.com`.
- In the network security group, allow inbound ports `80` and `443` from anywhere, and `22` from your own IP only. Do not open `5432` or `8000`.

**2. PostgreSQL**

```sh
sudo apt update && sudo apt install -y postgresql git curl
sudo -u postgres createuser --pwprompt todo_user
sudo -u postgres createdb --owner=todo_user todo
```

**3. The API**

Put this project in `~/todo-api` (for example with `git clone`), then:

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh && source ~/.local/bin/env
cd ~/todo-api
uv sync --locked
cp .env.example .env && chmod 600 .env
nano .env
```

Set `JWT_SECRET`, `DB_HOST=localhost`, `DB_NAME=todo`, `DB_USER=todo_user` and `DB_PASSWORD`. Then start it as a service:

```sh
sudo cp deploy/todo-api.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now todo-api
curl http://127.0.0.1:8000/healthy
uv run alembic stamp head
```

**4. HTTPS**

Install Caddy from its [official packages](https://caddyserver.com/docs/install#debian-ubuntu-raspbian), put your DNS name in `deploy/Caddyfile`, then:

```sh
sudo cp deploy/Caddyfile /etc/caddy/Caddyfile
sudo systemctl reload caddy
```

`https://YOUR-NAME.YOUR-REGION.cloudapp.azure.com/healthy` should now answer from any browser.

**5. Connect the React app**

On the React App Service, set `API_URL` to `https://YOUR-NAME.YOUR-REGION.cloudapp.azure.com`.

**Updating and logs**

```sh
git pull && uv sync --locked && sudo systemctl restart todo-api
journalctl -u todo-api -f
```
