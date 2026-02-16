#!/bin/bash

# HealthChain Private Blockchain - Health Check Script
# This script performs comprehensive health checks on the system

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
API_URL=${API_URL:-http://localhost:8000}
DB_HOST=${DB_HOST:-localhost}
DB_PORT=${DB_PORT:-5432}
REDIS_HOST=${REDIS_HOST:-localhost}
REDIS_PORT=${REDIS_PORT:-6379}

# Counters
CHECKS_PASSED=0
CHECKS_FAILED=0
CHECKS_WARNING=0

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}HealthChain Private Blockchain${NC}"
echo -e "${BLUE}Health Check${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""

# Function to check service
check_service() {
    local name=$1
    local command=$2
    
    if eval "$command" > /dev/null 2>&1; then
        echo -e "${GREEN}✓${NC} $name"
        ((CHECKS_PASSED++))
    else
        echo -e "${RED}✗${NC} $name"
        ((CHECKS_FAILED++))
    fi
}

# Function to check with warning
check_warning() {
    local name=$1
    local command=$2
    
    if eval "$command" > /dev/null 2>&1; then
        echo -e "${YELLOW}⚠${NC} $name"
        ((CHECKS_WARNING++))
    else
        echo -e "${RED}✗${NC} $name"
        ((CHECKS_FAILED++))
    fi
}

# Check Docker
echo -e "${BLUE}Docker Services:${NC}"
check_service "Docker daemon" "docker ps > /dev/null"
check_service "Docker Compose" "docker-compose --version > /dev/null"

# Check containers
echo ""
echo -e "${BLUE}Containers:${NC}"
check_service "PostgreSQL container" "docker-compose ps postgres | grep -q Up"
check_service "Blockchain API container" "docker-compose ps blockchain-api | grep -q Up"
check_service "Redis container" "docker-compose ps redis | grep -q Up || true"

# Check API
echo ""
echo -e "${BLUE}API Health:${NC}"
check_service "API is responding" "curl -f $API_URL/health > /dev/null 2>&1"
check_service "API docs available" "curl -f $API_URL/docs > /dev/null 2>&1"

# Check API endpoints
echo ""
echo -e "${BLUE}API Endpoints:${NC}"
check_service "GET /blocks" "curl -f $API_URL/blocks > /dev/null 2>&1"
check_service "GET /state" "curl -f $API_URL/state > /dev/null 2>&1"
check_service "GET /policies" "curl -f $API_URL/policies > /dev/null 2>&1"
check_service "GET /claims" "curl -f $API_URL/claims > /dev/null 2>&1"

# Check database
echo ""
echo -e "${BLUE}Database:${NC}"
check_service "PostgreSQL is running" "docker-compose exec -T postgres pg_isready -U ${DB_USER:-healthchain} > /dev/null 2>&1"

# Check database connectivity
if docker-compose ps postgres | grep -q Up; then
    # Get database stats
    echo ""
    echo -e "${BLUE}Database Statistics:${NC}"
    
    # Table count
    TABLE_COUNT=$(docker-compose exec -T postgres psql -U ${DB_USER:-healthchain} -d ${DB_NAME:-healthchain_blockchain} -t -c "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema NOT IN ('pg_catalog', 'information_schema');" 2>/dev/null || echo "0")
    echo -e "  Tables: $TABLE_COUNT"
    
    # Database size
    DB_SIZE=$(docker-compose exec -T postgres psql -U ${DB_USER:-healthchain} -d ${DB_NAME:-healthchain_blockchain} -t -c "SELECT pg_size_pretty(pg_database_size(current_database()));" 2>/dev/null || echo "unknown")
    echo -e "  Size: $DB_SIZE"
    
    # Connection count
    CONN_COUNT=$(docker-compose exec -T postgres psql -U ${DB_USER:-healthchain} -d ${DB_NAME:-healthchain_blockchain} -t -c "SELECT COUNT(*) FROM pg_stat_activity;" 2>/dev/null || echo "0")
    echo -e "  Connections: $CONN_COUNT"
fi

# Check Redis
echo ""
echo -e "${BLUE}Redis:${NC}"
if docker-compose ps redis | grep -q Up; then
    check_service "Redis is responding" "docker-compose exec -T redis redis-cli ping > /dev/null 2>&1"
    
    # Get Redis stats
    REDIS_MEMORY=$(docker-compose exec -T redis redis-cli info memory 2>/dev/null | grep used_memory_human | cut -d: -f2 || echo "unknown")
    echo -e "  Memory: $REDIS_MEMORY"
else
    echo -e "${YELLOW}⚠${NC} Redis is not running (optional)"
    ((CHECKS_WARNING++))
fi

# Check disk space
echo ""
echo -e "${BLUE}Disk Space:${NC}"
DISK_USAGE=$(df -h / | tail -1 | awk '{print $5}')
DISK_AVAILABLE=$(df -h / | tail -1 | awk '{print $4}')
echo -e "  Usage: $DISK_USAGE"
echo -e "  Available: $DISK_AVAILABLE"

if [[ ${DISK_USAGE%\%} -gt 90 ]]; then
    echo -e "${RED}✗${NC} Disk usage is critical (>90%)"
    ((CHECKS_FAILED++))
elif [[ ${DISK_USAGE%\%} -gt 80 ]]; then
    echo -e "${YELLOW}⚠${NC} Disk usage is high (>80%)"
    ((CHECKS_WARNING++))
else
    echo -e "${GREEN}✓${NC} Disk usage is normal"
    ((CHECKS_PASSED++))
fi

# Check memory
echo ""
echo -e "${BLUE}Memory:${NC}"
MEMORY_USAGE=$(free | grep Mem | awk '{printf("%.0f", $3/$2 * 100)}')
echo -e "  Usage: ${MEMORY_USAGE}%"

if [[ $MEMORY_USAGE -gt 90 ]]; then
    echo -e "${RED}✗${NC} Memory usage is critical (>90%)"
    ((CHECKS_FAILED++))
elif [[ $MEMORY_USAGE -gt 80 ]]; then
    echo -e "${YELLOW}⚠${NC} Memory usage is high (>80%)"
    ((CHECKS_WARNING++))
else
    echo -e "${GREEN}✓${NC} Memory usage is normal"
    ((CHECKS_PASSED++))
fi

# Check CPU
echo ""
echo -e "${BLUE}CPU:${NC}"
CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | cut -d'%' -f1)
echo -e "  Usage: ${CPU_USAGE}%"

if (( $(echo "$CPU_USAGE > 90" | bc -l) )); then
    echo -e "${RED}✗${NC} CPU usage is high (>90%)"
    ((CHECKS_FAILED++))
elif (( $(echo "$CPU_USAGE > 80" | bc -l) )); then
    echo -e "${YELLOW}⚠${NC} CPU usage is elevated (>80%)"
    ((CHECKS_WARNING++))
else
    echo -e "${GREEN}✓${NC} CPU usage is normal"
    ((CHECKS_PASSED++))
fi

# Check logs for errors
echo ""
echo -e "${BLUE}Recent Errors:${NC}"
ERROR_COUNT=$(docker-compose logs blockchain-api 2>/dev/null | grep -i "error" | wc -l || echo "0")
if [ "$ERROR_COUNT" -gt 0 ]; then
    echo -e "${YELLOW}⚠${NC} Found $ERROR_COUNT errors in logs"
    ((CHECKS_WARNING++))
else
    echo -e "${GREEN}✓${NC} No recent errors"
    ((CHECKS_PASSED++))
fi

# Summary
echo ""
echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}Health Check Summary${NC}"
echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}Passed:${NC}  $CHECKS_PASSED"
echo -e "${YELLOW}Warning:${NC} $CHECKS_WARNING"
echo -e "${RED}Failed:${NC}  $CHECKS_FAILED"
echo ""

# Exit code
if [ $CHECKS_FAILED -gt 0 ]; then
    echo -e "${RED}Health check FAILED${NC}"
    exit 1
elif [ $CHECKS_WARNING -gt 0 ]; then
    echo -e "${YELLOW}Health check PASSED with warnings${NC}"
    exit 0
else
    echo -e "${GREEN}Health check PASSED${NC}"
    exit 0
fi
