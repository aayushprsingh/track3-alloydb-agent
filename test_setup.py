"""
LogiQuery — AlloyDB Setup Test
=================================
Verifies that:
1. Environment variables are set correctly
2. Can connect to AlloyDB
3. Tables exist and have data
4. Basic query works

Usage:
    python test_setup.py
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))

from dotenv import load_dotenv
load_dotenv()


def test_env_vars():
    """Check that all required environment variables are set."""
    print("\n" + "=" * 60)
    print("TEST 1: Environment Variables")
    print("=" * 60)

    required = ["ALLOYDB_HOST", "ALLOYDB_PASSWORD"]
    optional = ["ALLOYDB_PORT", "ALLOYDB_USER", "ALLOYDB_NAME", "PROJECT_ID", "MODEL"]

    missing = []
    for var in required:
        val = os.getenv(var)
        if val:
            print(f"  ✓ {var}: {'*' * len(val) if var == 'ALLOYDB_PASSWORD' else val}")
        else:
            print(f"  ❌ {var}: NOT SET")
            missing.append(var)

    for var in optional:
        val = os.getenv(var)
        display = val if val else "(default)"
        print(f"  ℹ  {var}: {display}")

    if missing:
        print(f"\n  ❌ Missing required: {missing}")
        print("  → Copy app/.env.example to app/.env and fill in values")
        return False

    print("\n  ✅ All required env vars set!")
    return True


def test_connection():
    """Test that we can connect to AlloyDB."""
    print("\n" + "=" * 60)
    print("TEST 2: AlloyDB Connection")
    print("=" * 60)

    try:
        from app import db
        conn = db.get_db_connection()
        print(f"  ✓ Connected to AlloyDB")
        print(f"  ✓ Host: {os.getenv('ALLOYDB_HOST')}")
        print(f"  ✓ Database: {conn.info.dbname}")
        print(f"  ✓ User: {conn.info.user}")
        conn.close()
        return True
    except Exception as e:
        print(f"  ❌ Connection failed: {e}")
        print("  → Ensure AlloyDB public IP is enabled")
        print("  → Ensure 0.0.0.0/0 is in authorized networks")
        print("  → Check ALLOYDB_HOST and ALLOYDB_PASSWORD")
        return False


def test_tables():
    """Check that all expected tables exist."""
    print("\n" + "=" * 60)
    print("TEST 3: Database Tables")
    print("=" * 60)

    expected_tables = [
        "suppliers", "warehouses", "products",
        "shipments", "inventory", "tracking_events"
    ]

    try:
        from app import db
        result = db.execute_query(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = 'public' AND table_type = 'BASE TABLE'"
        )

        if "error" in result:
            print(f"  ❌ Error: {result['error']}")
            return False

        tables = {row["table_name"] for row in result["rows"]}
        print(f"  Found {len(tables)} tables:")

        all_found = True
        for table in expected_tables:
            if table in tables:
                print(f"  ✓ {table}")
            else:
                print(f"  ❌ {table} — MISSING (run sql/schema.sql)")
                all_found = False

        return all_found

    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def test_data_counts():
    """Check that tables have data."""
    print("\n" + "=" * 60)
    print("TEST 4: Data Loaded")
    print("=" * 60)

    checks = {
        "suppliers": "SELECT COUNT(*) as c FROM suppliers",
        "warehouses": "SELECT COUNT(*) as c FROM warehouses",
        "products": "SELECT COUNT(*) as c FROM products",
        "shipments": "SELECT COUNT(*) as c FROM shipments",
        "inventory": "SELECT COUNT(*) as c FROM inventory",
    }

    try:
        from app import db
        all_ok = True
        for name, query in checks.items():
            result = db.execute_query(query)
            if "error" in result:
                print(f"  ❌ {name}: error — {result['error']}")
                all_ok = False
            else:
                count = result["rows"][0]["c"]
                status = "✓" if count > 0 else "❌"
                print(f"  {status} {name}: {count} rows")

        if all_ok:
            print("\n  ✅ All tables have data!")
        else:
            print("\n  ⚠️  Some tables empty — run sql/seed.sql")

        return all_ok

    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def test_nl_query():
    """Test the NL query routing with a sample query."""
    print("\n" + "=" * 60)
    print("TEST 5: NL Query Routing")
    print("=" * 60)

    try:
        from app import db

        test_questions = [
            ("delayed shipments", "delayed_shipments"),
            ("shipment status summary", "shipments_by_status"),
            ("low inventory", "low_inventory"),
            ("warehouse capacity", "warehouse_utilization"),
        ]

        all_ok = True
        for nl, expected_key in test_questions:
            result = db.route_nl_query(nl)
            matched = result.get("query_key", "unknown")
            status = "✓" if matched == expected_key else "❌"
            print(f"  {status} '{nl}' → {matched}")
            if matched != expected_key:
                all_ok = False

        if all_ok:
            print("\n  ✅ NL routing working correctly!")
        return all_ok

    except Exception as e:
        print(f"  ❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    print("\n" + "╔" + "═" * 58 + "╗")
    print("║" + " 📦 LOGIQUERY — ALLOYDB SETUP TEST                  ║".center(58) + "║")
    print("╚" + "═" * 58 + "╝")

    results = []
    results.append(("Environment Variables", test_env_vars()))
    results.append(("AlloyDB Connection", test_connection()))
    results.append(("Database Tables", test_tables()))
    results.append(("Data Loaded", test_data_counts()))
    results.append(("NL Query Routing", test_nl_query()))

    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    all_passed = True
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}  {name}")
        if not passed:
            all_passed = False

    print()
    if all_passed:
        print("  🎉 All tests passed! Ready to deploy.")
        print("\n  Next steps:")
        print("  1. Run: bash deploy.sh (Linux/Mac)")
        print("     Or:  .\deploy.ps1 (Windows)")
        print("  2. Submit the Cloud Run URL to the hackathon portal")
    else:
        print("  ⚠️  Some tests failed. Fix above before deploying.")

    print()


if __name__ == "__main__":
    main()
