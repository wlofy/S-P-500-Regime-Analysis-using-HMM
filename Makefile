.PHONY: help install-backend install-frontend install setup dev test clean run-backend run-frontend docs

help:
	@echo "HMM S&P 500 Analysis - Available Commands"
	@echo "=========================================="
	@echo "Setup:"
	@echo "  make install              - Install all dependencies"
	@echo "  make install-backend      - Install backend dependencies"
	@echo "  make install-frontend     - Install frontend dependencies"
	@echo "  make setup                - Full project setup"
	@echo ""
	@echo "Development:"
	@echo "  make dev                  - Run backend + frontend concurrently"
	@echo "  make run-backend          - Run FastAPI backend only"
	@echo "  make run-frontend         - Run React frontend only"
	@echo ""
	@echo "Testing:"
	@echo "  make test                 - Run all tests"
	@echo "  make test-backend         - Run backend tests only"
	@echo "  make test-frontend        - Run frontend tests only"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean                - Remove cache and temp files"
	@echo "  make docs                 - Open documentation"
	@echo "  make lint-backend         - Lint backend code"
	@echo ""

install: install-backend install-frontend

install-backend:
	@echo "Installing backend dependencies..."
	cd backend && python -m venv venv
	. backend/venv/Scripts/activate && pip install -r backend/requirements.txt
	@echo "✓ Backend dependencies installed"

install-frontend:
	@echo "Installing frontend dependencies..."
	cd frontend && npm install
	@echo "✓ Frontend dependencies installed"

setup: install
	@echo "Creating .env file from template..."
	@if not exist .env copy .env.example .env
	@echo "✓ Setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "  1. Edit .env and add your FRED_API_KEY"
	@echo "  2. Run: make dev"

dev:
	@echo "Starting development servers..."
	@echo "Backend will run on http://localhost:8000"
	@echo "Frontend will run on http://localhost:3000"
	@echo "Docs: http://localhost:8000/api/v1/docs"
	@start "Backend" cmd /k "cd backend && . venv/Scripts/activate && uvicorn app.main:app --reload --port 8000"
	@timeout /t 2
	@start "Frontend" cmd /k "cd frontend && npm start"

run-backend:
	@echo "Starting FastAPI backend..."
	cd backend && . venv/Scripts/activate && uvicorn app.main:app --reload --port 8000

run-frontend:
	@echo "Starting React frontend..."
	cd frontend && npm start

test: test-backend test-frontend

test-backend:
	@echo "Running backend tests..."
	cd backend && . venv/Scripts/activate && pytest tests/ -v --tb=short

test-frontend:
	@echo "Running frontend tests..."
	cd frontend && npm test -- --watch=false

lint-backend:
	@echo "Linting backend code..."
	cd backend && . venv/Scripts/activate && pylint app/ --disable=all --enable=E,F

clean:
	@echo "Cleaning up..."
	@for /d /r backend %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d"
	@for /d /r backend %%d in (.pytest_cache) do @if exist "%%d" rmdir /s /q "%%d"
	@for /d /r frontend %%d in (node_modules) do @if exist "%%d" rmdir /s /q "%%d" 2>nul
	@if exist "backend/data/cache" rmdir /s /q backend/data/cache
	@echo "✓ Cleaned"

docs:
	@echo "Opening documentation..."
	@start README.md
	@start docs/ARCHITECTURE.md

.env:
	@echo "Creating .env from template..."
	@copy .env.example .env
	@echo "Edit .env and add your FRED_API_KEY"

# Docker targets (optional)
docker-build:
	docker-compose build

docker-up:
	docker-compose up

docker-down:
	docker-compose down
