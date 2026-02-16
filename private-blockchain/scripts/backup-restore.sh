#!/bin/bash

# HealthChain Private Blockchain - Backup and Restore Script
# This script manages database backups and restores

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
BACKUP_DIR="$PROJECT_ROOT/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Load environment variables
if [ -f "$PROJECT_ROOT/.env" ]; then
    export $(cat "$PROJECT_ROOT/.env" | grep -v '^#' | xargs)
fi

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}HealthChain Private Blockchain${NC}"
echo -e "${GREEN}Backup and Restore${NC}"
echo -e "${GREEN}========================================${NC}"

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

# Parse command line arguments
COMMAND=${1:-help}

case $COMMAND in
    backup)
        echo -e "${YELLOW}Creating database backup...${NC}"
        
        # Check if database is running
        if ! docker-compose ps postgres | grep -q "Up"; then
            echo -e "${RED}✗ PostgreSQL is not running${NC}"
            exit 1
        fi
        
        # Create backup
        BACKUP_FILE="$BACKUP_DIR/db_backup_$TIMESTAMP.sql"
        docker-compose exec -T postgres pg_dump \
            -U "${DB_USER:-healthchain}" \
            "${DB_NAME:-healthchain_blockchain}" \
            > "$BACKUP_FILE"
        
        # Compress backup
        gzip "$BACKUP_FILE"
        BACKUP_FILE="$BACKUP_FILE.gz"
        
        echo -e "${GREEN}✓ Backup created: $BACKUP_FILE${NC}"
        echo -e "${GREEN}  Size: $(du -h "$BACKUP_FILE" | cut -f1)${NC}"
        ;;
    
    backup-full)
        echo -e "${YELLOW}Creating full database backup (with data)...${NC}"
        
        # Check if database is running
        if ! docker-compose ps postgres | grep -q "Up"; then
            echo -e "${RED}✗ PostgreSQL is not running${NC}"
            exit 1
        fi
        
        # Create full backup
        BACKUP_FILE="$BACKUP_DIR/db_full_backup_$TIMESTAMP.sql"
        docker-compose exec -T postgres pg_dump \
            -U "${DB_USER:-healthchain}" \
            --verbose \
            --format=plain \
            "${DB_NAME:-healthchain_blockchain}" \
            > "$BACKUP_FILE"
        
        # Compress backup
        gzip "$BACKUP_FILE"
        BACKUP_FILE="$BACKUP_FILE.gz"
        
        echo -e "${GREEN}✓ Full backup created: $BACKUP_FILE${NC}"
        echo -e "${GREEN}  Size: $(du -h "$BACKUP_FILE" | cut -f1)${NC}"
        ;;
    
    backup-custom)
        TABLES=${2:-""}
        if [ -z "$TABLES" ]; then
            echo -e "${RED}✗ Please specify tables to backup${NC}"
            echo -e "${YELLOW}Usage: $0 backup-custom 'table1 table2 table3'${NC}"
            exit 1
        fi
        
        echo -e "${YELLOW}Creating custom backup for tables: $TABLES${NC}"
        
        # Check if database is running
        if ! docker-compose ps postgres | grep -q "Up"; then
            echo -e "${RED}✗ PostgreSQL is not running${NC}"
            exit 1
        fi
        
        # Create custom backup
        BACKUP_FILE="$BACKUP_DIR/db_custom_backup_$TIMESTAMP.sql"
        docker-compose exec -T postgres pg_dump \
            -U "${DB_USER:-healthchain}" \
            -t $TABLES \
            "${DB_NAME:-healthchain_blockchain}" \
            > "$BACKUP_FILE"
        
        # Compress backup
        gzip "$BACKUP_FILE"
        BACKUP_FILE="$BACKUP_FILE.gz"
        
        echo -e "${GREEN}✓ Custom backup created: $BACKUP_FILE${NC}"
        echo -e "${GREEN}  Size: $(du -h "$BACKUP_FILE" | cut -f1)${NC}"
        ;;
    
    restore)
        BACKUP_FILE=${2:-""}
        if [ -z "$BACKUP_FILE" ]; then
            echo -e "${RED}✗ Please specify backup file${NC}"
            echo -e "${YELLOW}Usage: $0 restore <backup_file>${NC}"
            exit 1
        fi
        
        if [ ! -f "$BACKUP_FILE" ]; then
            echo -e "${RED}✗ Backup file not found: $BACKUP_FILE${NC}"
            exit 1
        fi
        
        echo -e "${YELLOW}Restoring database from: $BACKUP_FILE${NC}"
        echo -e "${RED}WARNING: This will overwrite the current database!${NC}"
        read -p "Are you sure? (yes/no): " CONFIRM
        
        if [ "$CONFIRM" != "yes" ]; then
            echo -e "${YELLOW}Restore cancelled${NC}"
            exit 0
        fi
        
        # Check if database is running
        if ! docker-compose ps postgres | grep -q "Up"; then
            echo -e "${RED}✗ PostgreSQL is not running${NC}"
            exit 1
        fi
        
        # Decompress if needed
        if [[ "$BACKUP_FILE" == *.gz ]]; then
            echo -e "${YELLOW}Decompressing backup...${NC}"
            gunzip -c "$BACKUP_FILE" | docker-compose exec -T postgres psql \
                -U "${DB_USER:-healthchain}" \
                "${DB_NAME:-healthchain_blockchain}"
        else
            docker-compose exec -T postgres psql \
                -U "${DB_USER:-healthchain}" \
                "${DB_NAME:-healthchain_blockchain}" \
                < "$BACKUP_FILE"
        fi
        
        echo -e "${GREEN}✓ Database restored successfully${NC}"
        ;;
    
    list)
        echo -e "${YELLOW}Available backups:${NC}"
        if [ -d "$BACKUP_DIR" ] && [ "$(ls -A $BACKUP_DIR)" ]; then
            ls -lh "$BACKUP_DIR" | tail -n +2 | awk '{print "  " $9 " (" $5 ")"}'
        else
            echo -e "${YELLOW}  No backups found${NC}"
        fi
        ;;
    
    cleanup)
        DAYS=${2:-30}
        echo -e "${YELLOW}Removing backups older than $DAYS days...${NC}"
        
        if [ -d "$BACKUP_DIR" ]; then
            find "$BACKUP_DIR" -type f -mtime +$DAYS -delete
            echo -e "${GREEN}✓ Old backups removed${NC}"
        else
            echo -e "${YELLOW}  Backup directory not found${NC}"
        fi
        ;;
    
    verify)
        BACKUP_FILE=${2:-""}
        if [ -z "$BACKUP_FILE" ]; then
            echo -e "${RED}✗ Please specify backup file${NC}"
            echo -e "${YELLOW}Usage: $0 verify <backup_file>${NC}"
            exit 1
        fi
        
        if [ ! -f "$BACKUP_FILE" ]; then
            echo -e "${RED}✗ Backup file not found: $BACKUP_FILE${NC}"
            exit 1
        fi
        
        echo -e "${YELLOW}Verifying backup: $BACKUP_FILE${NC}"
        
        # Check file integrity
        if [[ "$BACKUP_FILE" == *.gz ]]; then
            if gzip -t "$BACKUP_FILE" 2>/dev/null; then
                echo -e "${GREEN}✓ Backup file is valid${NC}"
            else
                echo -e "${RED}✗ Backup file is corrupted${NC}"
                exit 1
            fi
        fi
        
        # Check file size
        SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
        echo -e "${GREEN}  Size: $SIZE${NC}"
        
        # Check modification time
        MTIME=$(stat -f %Sm -t "%Y-%m-%d %H:%M:%S" "$BACKUP_FILE" 2>/dev/null || stat -c %y "$BACKUP_FILE" | cut -d' ' -f1-2)
        echo -e "${GREEN}  Modified: $MTIME${NC}"
        ;;
    
    *)
        echo -e "${YELLOW}Usage: $0 {backup|backup-full|backup-custom|restore|list|cleanup|verify} [options]${NC}"
        echo ""
        echo -e "${GREEN}Commands:${NC}"
        echo -e "  backup              Create database backup"
        echo -e "  backup-full         Create full database backup"
        echo -e "  backup-custom       Create custom backup for specific tables"
        echo -e "  restore <file>      Restore database from backup"
        echo -e "  list                List available backups"
        echo -e "  cleanup [days]      Remove backups older than N days (default: 30)"
        echo -e "  verify <file>       Verify backup file integrity"
        echo ""
        echo -e "${GREEN}Examples:${NC}"
        echo -e "  $0 backup"
        echo -e "  $0 restore backups/db_backup_20240101_120000.sql.gz"
        echo -e "  $0 list"
        echo -e "  $0 cleanup 30"
        echo -e "  $0 verify backups/db_backup_20240101_120000.sql.gz"
        exit 1
        ;;
esac

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Operation Complete!${NC}"
echo -e "${GREEN}========================================${NC}"
