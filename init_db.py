import os
import sys
from urllib.parse import urlparse
from dotenv import load_dotenv
import pg8000.native

# Load environment variables from .env file
load_dotenv()

# Raw SQL schema definition
SQL_SCHEMA = """
-- Enable UUID generation extension if not enabled
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 1. Institutions Table
CREATE TABLE IF NOT EXISTS institutions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    location VARCHAR(255) DEFAULT 'Kanpur, UP' NOT NULL,
    contact_email VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 2. Requirements Table (The infrastructure needing an upgrade)
CREATE TABLE IF NOT EXISTS requirements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    institution_id UUID NOT NULL REFERENCES institutions(id) ON DELETE CASCADE,
    equipment_type VARCHAR(255) NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    status VARCHAR(50) NOT NULL CHECK (status IN ('open', 'bidding_closed', 'completed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 3. Vendors Table
CREATE TABLE IF NOT EXISTS vendors (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_name VARCHAR(255) NOT NULL,
    is_verified BOOLEAN DEFAULT FALSE NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 4. Bids Table (The Marketplace Loop)
CREATE TABLE IF NOT EXISTS bids (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    requirement_id UUID NOT NULL REFERENCES requirements(id) ON DELETE CASCADE,
    vendor_id UUID NOT NULL REFERENCES vendors(id) ON DELETE CASCADE,
    total_cost_inr NUMERIC NOT NULL CHECK (total_cost_inr >= 0),
    warranty_years INTEGER NOT NULL CHECK (warranty_years >= 0),
    status VARCHAR(50) NOT NULL CHECK (status IN ('pending', 'accepted', 'rejected')),
    proposal_text TEXT DEFAULT '' NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 5. Recyclers Table
CREATE TABLE IF NOT EXISTS recyclers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_name VARCHAR(255) NOT NULL,
    certification_id VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);

-- 6. E-Waste Manifests Table (The Disposal Loop - MANDATORY)
CREATE TABLE IF NOT EXISTS ewaste_manifests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    accepted_bid_id UUID NOT NULL REFERENCES bids(id) ON DELETE CASCADE,
    recycler_id UUID NOT NULL REFERENCES recyclers(id) ON DELETE CASCADE,
    estimated_hazardous_weight_kg NUMERIC NOT NULL CHECK (estimated_hazardous_weight_kg >= 0),
    manifest_status VARCHAR(50) NOT NULL CHECK (manifest_status IN ('pending_pickup', 'disposed_safely')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP NOT NULL
);
"""

def initialize_database():
    db_conn_str = os.getenv("SUPABASE_DB_CONN")

    # Guard check for unconfigured connection string
    if not db_conn_str or "[PASSWORD]" in db_conn_str or "[PROJECT-ID]" in db_conn_str or "your-project" in db_conn_str:
        print("[-] Error: SUPABASE_DB_CONN environment variable is not configured.")
        print("    Please edit the '.env' file and replace the placeholders with your actual Supabase DB connection details.")
        sys.exit(1)

    print("[*] Connecting to Supabase Database...")
    try:
        # Parse connection URI
        url = urlparse(db_conn_str)
        
        # Connect using pg8000 native Connection
        conn = pg8000.native.Connection(
            user=url.username,
            password=url.password,
            host=url.hostname,
            port=url.port or 5432,
            database=url.path.lstrip('/')
        )
        
        print("[*] Executing Database Schema Scaffolding SQL...")
        conn.run(SQL_SCHEMA)
        
        print("[+] Schema initialization successful!")
        print("[+] Tables are live and ready for connection: institutions, requirements, vendors, bids, recyclers, ewaste_manifests.")
        
    except pg8000.exceptions.Error as e:
        print(f"[-] Database Error: {e}")
        sys.exit(2)
    except Exception as e:
        print(f"[-] Unexpected Error: {e}")
        sys.exit(3)
    finally:
        if 'conn' in locals() and conn:
            conn.close()
            print("[*] Database connection closed.")

if __name__ == "__main__":
    initialize_database()
