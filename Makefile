.PHONY: up down build logs test migrate shell backend-shell frontend-shell clean

up:
	docker compose up -d

up-build:
	docker compose up -d --build

down:
	docker compose down

build:
	docker compose build

logs:
	docker compose logs -f

logs-backend:
	docker compose logs -f backend

logs-ollama:
	docker compose logs -f ollama

test:
	docker compose exec backend pytest --cov=app --cov-report=term-missing

migrate:
	docker compose exec backend alembic upgrade head

migrate-create:
	docker compose exec backend alembic revision --autogenerate -m "$(msg)"

backend-shell:
	docker compose exec backend bash

frontend-shell:
	docker compose exec frontend sh

ollama-pull:
	docker compose exec ollama ollama pull llama3:8b-instruct-q4_K_M
	docker compose exec ollama ollama pull nomic-embed-text

clean:
	docker compose down -v --remove-orphans
	docker system prune -f

restart:
	docker compose restart $(service)

status:
	docker compose ps
