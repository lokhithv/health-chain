#!/bin/bash

# HealthChain Private Blockchain - Database Migration Script
# This script manages database migrations using Alembic

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
ALEMBIC_DIR="$PROJECT_ROOT/alembic"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}HealthChain Private Blockchain${NC}"
echo -e "${GREEN}Database Migration${NC}"
echo -e "${GREEN}========================================${NC}"

# Check if alembic is installed
if ! command -v alembic &> /dev/null; then
    echo -e "${RED}✗ Alembic is not installed${NC}"
    echo -e "${YELLOW}Install it with: pip install alembic${NC}"
    exit 1
fi

# Parse command line arguments
COMMAND=${1:-status}

case $COMMAND in
    init)
        echo -e "${YELLOW}Initializing Alembic...${NC}"
        cd "$PROJECT_ROOT"
        alembic init alembic
        echo -e "${GREEN}✓ Alembic initialized${NC}"
        ;;
    
    revision)
        MESSAGE=${2:-"Auto migration"}
        echo -e "${YELLOW}Creating new migration: $MESSAGE${NC}"
        cd "$PROJECT_ROOT"
        alembic revision --autogenerate -m "$MESSAGE"
        echo -e "${GREEN}✓ Migration created${NC}"
        ;;
    
    upgrade)
        REVISION=${2:-head}
        echo -e "${YELLOW}Upgrading database to: $REVISION${NC}"
        cd "$PROJECT_ROOT"
        alembic upgrade "$REVISION"
        echo -e "${GREEN}✓ Database upgraded${NC}"
        ;;
    
    downgrade)
        REVISION=${2:-"-1"}
        echo -e "${YELLOW}Downgrading database to: $REVISION${NC}"
        cd "$PROJECT_ROOT"
        alembic downgrade "$REVISION"
        echo -e "${GREEN}✓ Database downgraded${NC}"
        ;;
    
    current)
        echo -e "${YELLOW}Current database revision:${NC}"
        cd "$PROJECT_ROOT"
        alembic current
        ;;
    
    history)
        echo -e "${YELLOW}Migration history:${NC}"
        cd "$PROJECT_ROOT"
        alembic history --verbose
        ;;
    
    status)
        echo -e "${YELLOW}Migration status:${NC}"
        cd "$PROJECT_ROOT"
        alembic current
        echo ""
        alembic heads
        ;;
    
    merge)
        echo -e "${YELLOW}Merging migration branches...${NC}"
        cd "$PROJECT_ROOT"
        alembic merge --autogenerate -m "Merge branches"
        echo -e "${GREEN}✓ Branches merged${NC}"
        ;;
    
    stamp)
        REVISION=${2:-head}
        echo -e "${YELLOW}Stamping database as: $REVISION${NC}"
        cd "$PROJECT_ROOT"
        alembic stamp "$REVISION"
        echo -e "${GREEN}✓ Database stamped${NC}"
        ;;
    
    *)
        echo -e "${YELLOW}Usage: $0 {init|revision|upgrade|downgrade|current|history|status|merge|stamp} [options]${NC}"
        echo ""
        echo -e "${GREEN}Commands:${NC}"
        echo -e "  init              Initialize Alembic"
        echo -e "  revision [msg]    Create new migration"
        echo -e "  upgrade [rev]     Upgrade to revision (default: head)"
        echo -e "  downgrade [rev]   Downgrade to revision (default: -1)"
        echo -e "  current           Show current revision"
        echo -e "  history           Show migration history"
        echo -e "  status            Show migration status"
        echo -e "  merge             Merge migration branches"
        echo -e "  stamp [rev]       Stamp database as revision"
        echo ""
        echo -e "${GREEN}Examples:${NC}"
        echo -e "  $0 revision 'Add user table'"
        echo -e "  $0 upgrade head"
        echo -e "  $0 downgrade -1"
        echo -e "  $0 current"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Migration Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
