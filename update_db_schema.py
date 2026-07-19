import os
import sys
from urllib.parse import urlparse
from dotenv import load_dotenv
import pg8000.native

# Load environment variables
load_dotenv()

# SQL schema update
SQL_UPDATE = """
-- 1. Create users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_text VARCHAR(255) NOT NULL, -- local mock prototype plaintext
    role VARCHAR(50) NOT NULL CHECK (role IN ('admin', 'organization', 'vendor', 'recycler')),
    associated_id UUID, -- references institutions(id), vendors(id), or recyclers(id)
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 2. Create comparison_categories table
CREATE TABLE IF NOT EXISTS comparison_categories (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL UNIQUE,
    legacy_power_watts NUMERIC, -- NULL for standalone
    upgrade_power_watts NUMERIC, -- NULL for standalone
    cost_per_unit NUMERIC NOT NULL,
    is_standalone BOOLEAN DEFAULT FALSE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 3. Seed default comparison categories
INSERT INTO comparison_categories (name, legacy_power_watts, upgrade_power_watts, cost_per_unit, is_standalone)
VALUES 
    ('Legacy T8 (36W) to Modern LED (18W)', 36.0, 18.0, 250.0, FALSE),
    ('Standard Fan (75W) to BLDC Fan (28W)', 75.0, 28.0, 3000.0, FALSE),
    ('Solar Panel Installation - On-Grid', NULL, NULL, 50000.0, TRUE),
    ('Solar Panel Installation - Off-Grid', NULL, NULL, 75000.0, TRUE),
    ('Solar Panel Installation - Hybrid', NULL, NULL, 95000.0, TRUE)
ON CONFLICT (name) DO NOTHING;

-- 4. Seed Admin user
INSERT INTO users (email, password_text, role)
VALUES ('admin@ecosync.com', 'admin123', 'admin')
ON CONFLICT (email) DO NOTHING;
"""

def update_schema():
    db_conn_str = os.getenv("SUPABASE_DB_CONN")

    if not db_conn_str or "your-project" in db_conn_str or "[PASSWORD]" in db_conn_str:
        print("[-] Error: SUPABASE_DB_CONN variable is not set correctly in .env.")
        sys.exit(1)

    print("[*] Connecting to Supabase Database...")
    try:
        url = urlparse(db_conn_str)
        conn = pg8000.native.Connection(
            user=url.username,
            password=url.password,
            host=url.hostname,
            port=url.port or 5432,
            database=url.path.lstrip('/')
        )
        
        print("[*] Running Schema Migration SQL...")
        conn.run(SQL_UPDATE)
        print("[+] Schema migration completed successfully!")
        
    except pg8000.exceptions.Error as e:
        print(f"[-] Database Error: {e}")
        sys.exit(2)
    except Exception as e:
        print(f"[-] Unexpected Error: {e}")
        sys.exit(3)
    finally:
        if 'conn' in locals() and conn:
            conn.close()
            print("[*] Connection closed.")

if __name__ == "__main__":
    update_schema()
