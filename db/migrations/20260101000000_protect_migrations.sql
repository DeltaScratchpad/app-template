-- migrate:up
-- dbmate keeps its list of finished migrations in schema_migrations. Only the login that runs them may change it, not
-- the one that the app has.
DO $$
DECLARE
    login text;
BEGIN
    FOR login IN
        SELECT DISTINCT grantee FROM information_schema.role_table_grants
        WHERE table_schema = 'public' AND table_name = 'schema_migrations' AND grantee <> current_user
    LOOP
        EXECUTE format('REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON schema_migrations FROM %I', login);
    END LOOP;
END $$;

-- migrate:down
