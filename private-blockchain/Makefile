.PHONY: help build up down logs test clean deploy-dev deploy-prod backup restore health-check

# Default target
help:
	@echo "HealthChain Private Blockchain - Makefile Commands"
	@echo ""
	@echo "Development:"
	@echo "  make build              Build Docker images"
	@echo "  make up                 Start services"
	@echo "  make down               Stop services"
	@echo "  make logs               View service logs"
	@echo "  make test               Run tests"
	@echo "  make clean              Clean up containers and volumes"
	@echo ""
	@echo "Deployment:"
	@echo "  make deploy-dev         Deploy to development"
	@echo "  make deploy-prod        Deploy to production"
	@echo ""
	@echo "Database:"
	@echo "  make migrate            Run database migrations"
	@echo "  make backup             Create database backup"
	@echo "  make restore            Restore from backup"
	@echo ""
	@echo "Monitoring:"
	@echo "  make health-check       Run health checks"
	@echo "  make logs-api           View API logs"
	@echo "  make logs-db            View database logs"
	@echo ""

# Build Docker images
build:
	@echo "Building Docker images..."
	docker-compose build

# Start services
up:
	@echo "Starting services..."
	docker-compose up -d
	@echo "Services started. API available at http://localhost:8000"

# Stop services
down:
	@echo "Stopping services..."
	docker-compose down

# View logs
logs:
	docker-compose logs -f

logs-api:
	docker-compose logs -f blockchain-api

logs-db:
	docker-compose logs -f postgres

# Run tests
test:
	@echo "Running tests..."
	docker-compose exec -T blockchain-api pytest tests/ -v

test-coverage:
	@echo "Running tests with coverage..."
	docker-compose exec -T blockchain-api pytest tests/ --cov=app --cov=core --cov=services --cov-report=html

# Clean up
clean:
	@echo "Cleaning up..."
	docker-compose down -v
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	@echo "Cleanup complete"

# Development deployment
deploy-dev:
	@echo "Deploying to development..."
	bash scripts/deploy-dev.sh

# Production deployment
deploy-prod:
	@echo "Deploying to production..."
	bash scripts/deploy-prod.sh

# Database migrations
migrate:
	@echo "Running database migrations..."
	docker-compose exec -T blockchain-api python -m alembic upgrade head

migrate-create:
	@echo "Creating new migration..."
	docker-compose exec -T blockchain-api python -m alembic revision --autogenerate -m "$(MSG)"

# Backup and restore
backup:
	@echo "Creating database backup..."
	bash scripts/backup-restore.sh backup

backup-full:
	@echo "Creating full database backup..."
	bash scripts/backup-restore.sh backup-full

restore:
	@echo "Restoring from backup..."
	bash scripts/backup-restore.sh restore $(FILE)

backup-list:
	@echo "Listing backups..."
	bash scripts/backup-restore.sh list

backup-cleanup:
	@echo "Cleaning up old backups..."
	bash scripts/backup-restore.sh cleanup $(DAYS)

# Health checks
health-check:
	@echo "Running health checks..."
	bash scripts/health-check.sh

# Development setup
setup-dev:
	@echo "Setting up development environment..."
	pip install -r requirements.txt
	docker-compose build
	docker-compose up -d
	docker-compose exec -T blockchain-api python -m alembic upgrade head
	@echo "Development environment ready!"

# Production setup
setup-prod:
	@echo "Setting up production environment..."
	@echo "Please ensure .env.production is configured"
	bash scripts/deploy-prod.sh

# Format code
format:
	@echo "Formatting code..."
	docker-compose exec -T blockchain-api black app core services models database
	docker-compose exec -T blockchain-api isort app core services models database

# Lint code
lint:
	@echo "Linting code..."
	docker-compose exec -T blockchain-api flake8 app core services models database
	docker-compose exec -T blockchain-api pylint app core services models database

# Type checking
type-check:
	@echo "Type checking..."
	docker-compose exec -T blockchain-api mypy app core services models database

# Security check
security-check:
	@echo "Running security checks..."
	docker-compose exec -T blockchain-api bandit -r app core services models database

# Database shell
db-shell:
	docker-compose exec postgres psql -U $(DB_USER) -d $(DB_NAME)

# API shell
api-shell:
	docker-compose exec blockchain-api python

# View API documentation
docs:
	@echo "Opening API documentation..."
	@command -v open >/dev/null 2>&1 && open http://localhost:8000/docs || echo "Visit http://localhost:8000/docs"

# Performance profiling
profile:
	@echo "Running performance profiling..."
	docker-compose exec -T blockchain-api python -m cProfile -s cumulative app/main.py

# Generate API documentation
generate-docs:
	@echo "Generating API documentation..."
	docker-compose exec -T blockchain-api python scripts/generate-docs.py

# Database stats
db-stats:
	@echo "Database statistics..."
	docker-compose exec -T postgres psql -U $(DB_USER) -d $(DB_NAME) -c "SELECT * FROM blockchain.get_db_stats();"

# Connection stats
db-connections:
	@echo "Database connections..."
	docker-compose exec -T postgres psql -U $(DB_USER) -d $(DB_NAME) -c "SELECT * FROM blockchain.get_connection_stats();"

# Slow queries
db-slow-queries:
	@echo "Slow queries..."
	docker-compose exec -T postgres psql -U $(DB_USER) -d $(DB_NAME) -c "SELECT * FROM blockchain.get_slow_queries(1000);"

# Restart services
restart:
	@echo "Restarting services..."
	docker-compose restart

# Restart specific service
restart-api:
	@echo "Restarting API..."
	docker-compose restart blockchain-api

restart-db:
	@echo "Restarting database..."
	docker-compose restart postgres

# Version info
version:
	@echo "HealthChain Private Blockchain - Version Info"
	@echo "Python: $$(python --version)"
	@echo "Docker: $$(docker --version)"
	@echo "Docker Compose: $$(docker-compose --version)"
	@echo "FastAPI: $$(docker-compose exec -T blockchain-api python -c 'import fastapi; print(fastapi.__version__)')"
	@echo "SQLAlchemy: $$(docker-compose exec -T blockchain-api python -c 'import sqlalchemy; print(sqlalchemy.__version__)')"
