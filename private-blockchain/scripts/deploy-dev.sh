#!/bin/bash

# HealthChain Private Blockchain - Development Deployment Script
# This script sets up and deploys the blockchain in development environment

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ENV_FILE="$PROJECT_ROOT/.env"
ENV_EXAMPLE="$PROJECT_ROOT/.env.example"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}HealthChain Private Blockchain${NC}"
echo -e "${GREEN}Development Deployment${NC}"
echo -e "${GREEN}========================================${NC}"

# Check if .env file exists
if [ ! -f "$ENV_FILE" ]; then
    echo -e "${YELLOW}Creating .env file from .env.example...${NC}"
    if [ -f "$ENV_EXAMPLE" ]; then
        cp "$ENV_EXAMPLE" "$ENV_FILE"
        echo -e "${GREEN}✓ .env file created${NC}"
    else
        echo -e "${RED}✗ .env.example not found${NC}"
        exit 1
    fi
fi

# Load environment variables
export $(cat "$ENV_FILE" | grep -v '^#' | xargs)

echo -e "${YELLOW}Stopping existing containers...${NC}"
docker-compose down || true

echo -e "${YELLOW}Building Docker images...${NC}"
docker-compose build

echo -e "${YELLOW}Starting services...${NC}"
docker-compose up -d

echo -e "${YELLOW}Waiting for services to be ready...${NC}"
sleep 10

# Check if services are running
if docker-compose ps | grep -q "blockchain-api.*Up"; then
    echo -e "${GREEN}✓ Blockchain API is running${NC}"
else
    echo -e "${RED}✗ Blockchain API failed to start${NC}"
    docker-compose logs blockchain-api
    exit 1
fi

if docker-compose ps | grep -q "postgres.*Up"; then
    echo -e "${GREEN}✓ PostgreSQL is running${NC}"
else
    echo -e "${RED}✗ PostgreSQL failed to start${NC}"
    docker-compose logs postgres
    exit 1
fi

echo -e "${YELLOW}Running database migrations...${NC}"
docker-compose exec -T blockchain-api python -m alembic upgrade head || true

echo -e "${YELLOW}Running tests...${NC}"
docker-compose exec -T blockchain-api pytest tests/ -v --tb=short || true

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deployment Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "${GREEN}Services:${NC}"
echo -e "  API: http://localhost:8000"
echo -e "  API Docs: http://localhost:8000/docs"
echo -e "  Database: localhost:5432"
echo ""
echo -e "${GREEN}Useful commands:${NC}"
echo -e "  View logs: docker-compose logs -f blockchain-api"
echo -e "  Stop services: docker-compose down"
echo -e "  Run tests: docker-compose exec blockchain-api pytest tests/"
echo ""
