.PHONY: help install install-backend install-frontend dev dev-backend dev-frontend test lint format clean data-download data-update db-init

# Default target - show help
help:
	@echo "CricketLogic Development Makefile"
	@echo "=================================="
	@echo ""
	@echo "Setup Commands:"
	@echo "  make install          - Install all dependencies (backend + frontend)"
	@echo "  make install-backend  - Install Python/backend dependencies with uv"
	@echo "  make install-frontend - Install Node/frontend dependencies"
	@echo ""
	@echo "Development Commands:"
	@echo "  make dev              - Run both backend and frontend (parallel)"
	@echo "  make dev-backend      - Run backend server only"
	@echo "  make dev-frontend     - Run frontend dev server only"
	@echo ""
	@echo "Data Commands:"
	@echo "  make db-init          - Initialize empty database"
	@echo "  make data-sample      - Download sample data (recent 7 days)"
	@echo "  make data-full        - Download all match data (20k+ matches)"
	@echo "  make data-update      - Auto-update with recent matches"
	@echo "  make data-registry    - Download player registry"
	@echo ""
	@echo "Quality Commands:"
	@echo "  make test             - Run all tests"
	@echo "  make lint             - Run linters (ruff + eslint)"
	@echo "  make format           - Format code (ruff + prettier)"
	@echo "  make typecheck        - Run type checkers (mypy + vue-tsc)"
	@echo ""
	@echo "Utility Commands:"
	@echo "  make clean            - Clean build artifacts and caches"
	@echo "  make clean-data       - Remove database file"
	@echo "  make env-example      - Create example .env files"
	@echo "  make help             - Show this help message"
	@echo ""
	@echo "Environment Variables:"
	@echo "  DB_PATH                     - Database file path (default: cricket.duckdb)"
	@echo "  API_PORT                    - Backend port (default: 8000)"
	@echo "  CRICKETLOGIC_API_TOKEN      - Optional API token for AI features"
	@echo "  GOOGLE_CLIENT_ID            - Optional Google OAuth client ID"
	@echo "  CRICKETLOGIC_DSPY_MODEL     - DSPy model (e.g., claude-3-5-sonnet-20241022)"
	@echo "  CRICKETLOGIC_DSPY_API_KEY   - API key for DSPy model"

# Variables
DB_PATH ?= cricket.duckdb
API_PORT ?= 8000
BACKEND_HOST ?= 0.0.0.0

# ============================================================================
# Installation Commands
# ============================================================================

install: install-backend install-frontend
	@echo "✅ All dependencies installed!"

install-backend:
	@echo "📦 Installing backend dependencies..."
	uv sync
	@echo "✅ Backend dependencies installed!"

install-frontend:
	@echo "📦 Installing frontend dependencies..."
	cd cricketlogic-ui && npm install
	@echo "✅ Frontend dependencies installed!"

# ============================================================================
# Development Commands
# ============================================================================

dev:
	@echo "🚀 Starting development servers (backend + frontend)..."
	@echo "   Backend:  http://$(BACKEND_HOST):$(API_PORT)"
	@echo "   Frontend: http://localhost:5173"
	@echo ""
	@echo "Press Ctrl+C to stop both servers"
	@echo ""
	@trap 'kill 0' EXIT; \
		$(MAKE) dev-backend & \
		$(MAKE) dev-frontend & \
		wait

dev-backend:
	@echo "🔧 Starting backend server..."
	@if [ -z "$$CRICKETLOGIC_API_TOKEN" ] && [ -z "$$GOOGLE_CLIENT_ID" ]; then \
		echo "⚠️  Warning: No authentication configured"; \
		echo "   AI Agent features will not work without CRICKETLOGIC_API_TOKEN or GOOGLE_CLIENT_ID"; \
		echo "   Regular data queries will work fine."; \
		echo ""; \
		uv run cricketlogic serve --host $(BACKEND_HOST) --port $(API_PORT) --db-path $(DB_PATH); \
	else \
		uv run cricketlogic serve --host $(BACKEND_HOST) --port $(API_PORT) --db-path $(DB_PATH) \
			$${CRICKETLOGIC_API_TOKEN:+--api-token "$$CRICKETLOGIC_API_TOKEN"} \
			$${GOOGLE_CLIENT_ID:+--google-client-id "$$GOOGLE_CLIENT_ID"}; \
	fi

dev-frontend:
	@echo "🎨 Starting frontend dev server..."
	cd cricketlogic-ui && npm run dev

# ============================================================================
# Data Commands
# ============================================================================

db-init:
	@echo "🗄️  Initializing database..."
	@if [ -f "$(DB_PATH)" ]; then \
		echo "⚠️  Database already exists at $(DB_PATH)"; \
		read -p "Delete and recreate? [y/N] " confirm; \
		if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
			rm -f $(DB_PATH); \
			echo "✅ Database removed"; \
		else \
			echo "❌ Cancelled"; \
			exit 1; \
		fi; \
	fi
	@echo "Creating empty database..."
	@uv run python -c "from cricketlogic import CricketDB; db = CricketDB('$(DB_PATH)'); db.close()"
	@echo "✅ Database initialized at $(DB_PATH)"

data-sample:
	@echo "📥 Downloading sample data (last 7 days)..."
	uv run cricketlogic download recent --days 7 --db-path $(DB_PATH)
	@echo "✅ Sample data downloaded!"

data-full:
	@echo "📥 Downloading all match data (~20,000 matches, ~100MB)..."
	@echo "⚠️  This will take several minutes..."
	@read -p "Continue? [y/N] " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		uv run cricketlogic download all --db-path $(DB_PATH); \
		echo "✅ All data downloaded!"; \
	else \
		echo "❌ Cancelled"; \
	fi

data-update:
	@echo "🔄 Auto-updating with recent matches..."
	uv run cricketlogic download auto-update --days 7 --db-path $(DB_PATH)
	@echo "✅ Database updated!"

data-registry:
	@echo "👥 Downloading player registry..."
	uv run cricketlogic download registry --db-path $(DB_PATH)
	@echo "✅ Player registry downloaded!"

# Quick start - sample data + registry
data-quickstart: data-sample data-registry
	@echo "✅ Quick start data ready!"
	@echo "   Run 'make dev' to start the servers"

# ============================================================================
# Quality Commands
# ============================================================================

test:
	@echo "🧪 Running tests..."
	uv run pytest tests/ --tb=short -v
	@echo "✅ Tests passed!"

lint:
	@echo "🔍 Linting backend..."
	uv run ruff check cricketlogic/
	@echo "🔍 Linting frontend..."
	cd cricketlogic-ui && npm run lint
	@echo "✅ Linting complete!"

format:
	@echo "✨ Formatting backend..."
	uv run ruff format cricketlogic/
	@echo "✨ Formatting frontend..."
	cd cricketlogic-ui && npm run format
	@echo "✅ Formatting complete!"

typecheck:
	@echo "🔎 Type checking backend..."
	uv run mypy cricketlogic/
	@echo "🔎 Type checking frontend..."
	cd cricketlogic-ui && npm run type-check
	@echo "✅ Type checking complete!"

# ============================================================================
# Utility Commands
# ============================================================================

clean:
	@echo "🧹 Cleaning build artifacts..."
	rm -rf .pytest_cache
	rm -rf .ruff_cache
	rm -rf .mypy_cache
	rm -rf __pycache__
	rm -rf cricketlogic/__pycache__
	rm -rf cricketlogic-ui/dist
	rm -rf cricketlogic-ui/node_modules/.vite
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "✅ Cleaned!"

clean-data:
	@echo "🗑️  Removing database..."
	@read -p "Delete $(DB_PATH)? [y/N] " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		rm -f $(DB_PATH); \
		echo "✅ Database removed"; \
	else \
		echo "❌ Cancelled"; \
	fi

env-example:
	@echo "📝 Creating example .env files..."
	@echo "# CricketLogic Backend Environment" > .env.example
	@echo "CRICKETLOGIC_API_TOKEN=your-secret-token-here" >> .env.example
	@echo "GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com" >> .env.example
	@echo "CRICKETLOGIC_DSPY_MODEL=claude-3-5-sonnet-20241022" >> .env.example
	@echo "CRICKETLOGIC_DSPY_API_KEY=your-anthropic-or-openai-key" >> .env.example
	@echo "" >> .env.example
	@echo "# CricketLogic Frontend Environment" > cricketlogic-ui/.env.example
	@echo "VITE_API_BASE_URL=http://localhost:8000" >> cricketlogic-ui/.env.example
	@echo "VITE_API_TOKEN=your-secret-token-here" >> cricketlogic-ui/.env.example
	@echo "VITE_GOOGLE_CLIENT_ID=your-google-client-id.apps.googleusercontent.com" >> cricketlogic-ui/.env.example
	@echo "✅ Created .env.example files"
	@echo "   Copy and edit them:"
	@echo "   cp .env.example .env"
	@echo "   cp cricketlogic-ui/.env.example cricketlogic-ui/.env"

# ============================================================================
# Special Targets
# ============================================================================

# Complete setup from scratch
setup-fresh: install db-init data-quickstart env-example
	@echo ""
	@echo "✨ Fresh setup complete!"
	@echo ""
	@echo "Next steps:"
	@echo "  1. (Optional) Configure authentication:"
	@echo "     cp .env.example .env"
	@echo "     cp cricketlogic-ui/.env.example cricketlogic-ui/.env"
	@echo "     Edit the .env files with your tokens"
	@echo ""
	@echo "  2. Start development servers:"
	@echo "     make dev"
	@echo ""
	@echo "  3. Open http://localhost:5173 in your browser"
	@echo ""

# Info target
info:
	@echo "CricketLogic Development Environment"
	@echo "===================================="
	@echo ""
	@echo "Database:"
	@echo "  Path:     $(DB_PATH)"
	@echo "  Exists:   $$(if [ -f $(DB_PATH) ]; then echo 'Yes'; else echo 'No'; fi)"
	@if [ -f "$(DB_PATH)" ]; then \
		echo "  Size:     $$(du -h $(DB_PATH) | cut -f1)"; \
	fi
	@echo ""
	@echo "Backend:"
	@echo "  Python:   $$(uv run python --version 2>&1)"
	@echo "  UV:       $$(uv --version 2>&1)"
	@echo ""
	@echo "Frontend:"
	@if [ -d "cricketlogic-ui/node_modules" ]; then \
		echo "  Node:     $$(node --version 2>&1)"; \
		echo "  NPM:      $$(npm --version 2>&1)"; \
	else \
		echo "  Status:   Not installed (run 'make install-frontend')"; \
	fi
	@echo ""
	@echo "Environment:"
	@echo "  API Token:     $$(if [ -n "$$CRICKETLOGIC_API_TOKEN" ]; then echo 'Set'; else echo 'Not set'; fi)"
	@echo "  Google OAuth:  $$(if [ -n "$$GOOGLE_CLIENT_ID" ]; then echo 'Set'; else echo 'Not set'; fi)"
	@echo "  DSPy Model:    $$(if [ -n "$$CRICKETLOGIC_DSPY_MODEL" ]; then echo "$$CRICKETLOGIC_DSPY_MODEL"; else echo 'Not set'; fi)"
