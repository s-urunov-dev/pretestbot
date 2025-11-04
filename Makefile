.PHONY: help install-deps run run-bot run-api run-frontend run-all migrate upgrade downgrade stamp-head resetdb initdb

install-deps:
	pip install -r requirements.txt

npm-install:
	npm install

migrate:
	@if [ -z "$(m)" ]; then \
		echo "Error: Migration message required. Usage: make migrate m=\"your message\""; \
		exit 1; \
	fi
	alembic revision --autogenerate -m "$(m)"

upgrade:
	alembic upgrade head

downgrade:
	alembic downgrade -1

stamp-head:
	alembic stamp head

resetdb:
	rm -f pretest.db
	alembic upgrade head

initdb: resetdb
	@echo "✅ Database initialized successfully!"

run-bot:
	@echo "🤖 Starting Telegram Bot..."
	python -m bot.main

run-api:
	@echo "⚙️  Starting FastAPI Server (Port 8000)..."
	uvicorn bot.api.main:app --reload --host 0.0.0.0 --port 8000


