set dotenv-load

set windows-shell := ["powershell.exe", "-Command"]
lint:
    uv run ruff check . --fix
    uv run ruff format .
    uv run ruff check .

test-all:
    uv run pytest -s 

api:
    uv run uvicorn src.main:app --reload

build:
    docker compose up --build -d

clean:
    docker compose down

db:
    docker compose exec db psql -U $POSTGRES_USER -d $POSTGRES_DB