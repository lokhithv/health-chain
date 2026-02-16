-- HealthChain Private Blockchain - Database Initialization Script
-- This script initializes the PostgreSQL database with required extensions and schemas

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Create schemas
CREATE SCHEMA IF NOT EXISTS blockchain;
CREATE SCHEMA IF NOT EXISTS audit;

-- Set search path
ALTER DATABASE healthchain_blockchain SET search_path TO blockchain, audit, public;

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_blocks_index ON blockchain.blocks(index);
CREATE INDEX IF NOT EXISTS idx_blocks_timestamp ON blockchain.blocks(timestamp);
CREATE INDEX IF NOT EXISTS idx_transactions_sender ON blockchain.transactions(sender);
CREATE INDEX IF NOT EXISTS idx_transactions_status ON blockchain.transactions(status);
CREATE INDEX IF NOT EXISTS idx_policies_holder ON blockchain.policies(holder_id);
CREATE INDEX IF NOT EXISTS idx_policies_status ON blockchain.policies(status);
CREATE INDEX IF NOT EXISTS idx_claims_policy ON blockchain.claims(policy_id);
CREATE INDEX IF NOT EXISTS idx_claims_status ON blockchain.claims(status);
CREATE INDEX IF NOT EXISTS idx_fitness_user ON blockchain.fitness_data(user_id);
CREATE INDEX IF NOT EXISTS idx_fitness_timestamp ON blockchain.fitness_data(timestamp);
CREATE INDEX IF NOT EXISTS idx_audit_entity ON audit.audit_logs(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit.audit_logs(timestamp);

-- Grant permissions
GRANT USAGE ON SCHEMA blockchain TO healthchain;
GRANT USAGE ON SCHEMA audit TO healthchain;
GRANT CREATE ON SCHEMA blockchain TO healthchain;
GRANT CREATE ON SCHEMA audit TO healthchain;

-- Create roles if they don't exist
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'healthchain_admin') THEN
        CREATE ROLE healthchain_admin WITH LOGIN PASSWORD 'CHANGE_ME';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'healthchain_readonly') THEN
        CREATE ROLE healthchain_readonly WITH LOGIN PASSWORD 'CHANGE_ME';
    END IF;
END
$$;

-- Grant permissions to roles
GRANT ALL PRIVILEGES ON SCHEMA blockchain TO healthchain_admin;
GRANT ALL PRIVILEGES ON SCHEMA audit TO healthchain_admin;
GRANT SELECT ON ALL TABLES IN SCHEMA blockchain TO healthchain_readonly;
GRANT SELECT ON ALL TABLES IN SCHEMA audit TO healthchain_readonly;

-- Create audit trigger function
CREATE OR REPLACE FUNCTION audit.audit_trigger()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO audit.audit_logs (
        entity_type,
        entity_id,
        action,
        old_values,
        new_values,
        changed_by,
        changed_at
    ) VALUES (
        TG_TABLE_NAME,
        NEW.id,
        TG_OP,
        to_jsonb(OLD),
        to_jsonb(NEW),
        current_user,
        now()
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create audit logs table
CREATE TABLE IF NOT EXISTS audit.audit_logs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    entity_type VARCHAR(255) NOT NULL,
    entity_id VARCHAR(255) NOT NULL,
    action VARCHAR(50) NOT NULL,
    old_values JSONB,
    new_values JSONB,
    changed_by VARCHAR(255),
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create index on audit logs
CREATE INDEX IF NOT EXISTS idx_audit_logs_entity ON audit.audit_logs(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_timestamp ON audit.audit_logs(changed_at);

-- Create function to clean old audit logs
CREATE OR REPLACE FUNCTION audit.cleanup_old_logs()
RETURNS void AS $$
BEGIN
    DELETE FROM audit.audit_logs
    WHERE changed_at < NOW() - INTERVAL '1 year';
END;
$$ LANGUAGE plpgsql;

-- Create function to get entity history
CREATE OR REPLACE FUNCTION audit.get_entity_history(
    p_entity_type VARCHAR,
    p_entity_id VARCHAR
)
RETURNS TABLE (
    id UUID,
    action VARCHAR,
    old_values JSONB,
    new_values JSONB,
    changed_by VARCHAR,
    changed_at TIMESTAMP
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        audit_logs.id,
        audit_logs.action,
        audit_logs.old_values,
        audit_logs.new_values,
        audit_logs.changed_by,
        audit_logs.changed_at
    FROM audit.audit_logs
    WHERE entity_type = p_entity_type
    AND entity_id = p_entity_id
    ORDER BY changed_at DESC;
END;
$$ LANGUAGE plpgsql;

-- Create function to get recent changes
CREATE OR REPLACE FUNCTION audit.get_recent_changes(
    p_hours INTEGER DEFAULT 24
)
RETURNS TABLE (
    id UUID,
    entity_type VARCHAR,
    entity_id VARCHAR,
    action VARCHAR,
    changed_by VARCHAR,
    changed_at TIMESTAMP
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        audit_logs.id,
        audit_logs.entity_type,
        audit_logs.entity_id,
        audit_logs.action,
        audit_logs.changed_by,
        audit_logs.changed_at
    FROM audit.audit_logs
    WHERE changed_at > NOW() - (p_hours || ' hours')::INTERVAL
    ORDER BY changed_at DESC;
END;
$$ LANGUAGE plpgsql;

-- Create materialized view for audit summary
CREATE MATERIALIZED VIEW IF NOT EXISTS audit.audit_summary AS
SELECT
    entity_type,
    action,
    COUNT(*) as count,
    MAX(changed_at) as last_change
FROM audit.audit_logs
GROUP BY entity_type, action;

-- Create index on materialized view
CREATE INDEX IF NOT EXISTS idx_audit_summary_entity ON audit.audit_summary(entity_type);

-- Grant permissions on functions
GRANT EXECUTE ON FUNCTION audit.audit_trigger() TO healthchain_admin;
GRANT EXECUTE ON FUNCTION audit.cleanup_old_logs() TO healthchain_admin;
GRANT EXECUTE ON FUNCTION audit.get_entity_history(VARCHAR, VARCHAR) TO healthchain_readonly;
GRANT EXECUTE ON FUNCTION audit.get_recent_changes(INTEGER) TO healthchain_readonly;

-- Create scheduled job for cleanup (requires pg_cron extension)
-- SELECT cron.schedule('cleanup-audit-logs', '0 2 * * *', 'SELECT audit.cleanup_old_logs()');

-- Create health check table
CREATE TABLE IF NOT EXISTS blockchain.health_check (
    id SERIAL PRIMARY KEY,
    check_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50),
    details JSONB
);

-- Create index on health check
CREATE INDEX IF NOT EXISTS idx_health_check_time ON blockchain.health_check(check_time);

-- Insert initial health check
INSERT INTO blockchain.health_check (status, details)
VALUES ('initialized', '{"message": "Database initialized successfully"}');

-- Create function to get database stats
CREATE OR REPLACE FUNCTION blockchain.get_db_stats()
RETURNS TABLE (
    table_name VARCHAR,
    row_count BIGINT,
    size_mb NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        schemaname || '.' || tablename as table_name,
        n_live_tup as row_count,
        ROUND(pg_total_relation_size(schemaname || '.' || tablename) / 1024.0 / 1024.0, 2) as size_mb
    FROM pg_stat_user_tables
    ORDER BY pg_total_relation_size(schemaname || '.' || tablename) DESC;
END;
$$ LANGUAGE plpgsql;

-- Grant permissions on stats function
GRANT EXECUTE ON FUNCTION blockchain.get_db_stats() TO healthchain_readonly;

-- Create function to get connection stats
CREATE OR REPLACE FUNCTION blockchain.get_connection_stats()
RETURNS TABLE (
    database VARCHAR,
    user_name VARCHAR,
    connection_count BIGINT,
    state VARCHAR
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        datname as database,
        usename as user_name,
        COUNT(*) as connection_count,
        state
    FROM pg_stat_activity
    WHERE datname IS NOT NULL
    GROUP BY datname, usename, state
    ORDER BY connection_count DESC;
END;
$$ LANGUAGE plpgsql;

-- Grant permissions on connection stats function
GRANT EXECUTE ON FUNCTION blockchain.get_connection_stats() TO healthchain_readonly;

-- Create function to get slow queries
CREATE OR REPLACE FUNCTION blockchain.get_slow_queries(
    p_min_duration_ms INTEGER DEFAULT 1000
)
RETURNS TABLE (
    query TEXT,
    calls BIGINT,
    total_time NUMERIC,
    mean_time NUMERIC,
    max_time NUMERIC
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        query,
        calls,
        ROUND(total_time::NUMERIC, 2) as total_time,
        ROUND(mean_time::NUMERIC, 2) as mean_time,
        ROUND(max_time::NUMERIC, 2) as max_time
    FROM pg_stat_statements
    WHERE mean_time > p_min_duration_ms
    ORDER BY mean_time DESC
    LIMIT 20;
END;
$$ LANGUAGE plpgsql;

-- Grant permissions on slow queries function
GRANT EXECUTE ON FUNCTION blockchain.get_slow_queries(INTEGER) TO healthchain_readonly;

-- Create comment on database
COMMENT ON DATABASE healthchain_blockchain IS 'HealthChain Private Blockchain Database';
COMMENT ON SCHEMA blockchain IS 'Blockchain core data and state';
COMMENT ON SCHEMA audit IS 'Audit trail and logging';

-- Log initialization
INSERT INTO blockchain.health_check (status, details)
VALUES ('setup_complete', '{"message": "Database setup completed", "timestamp": "' || NOW() || '"}');
