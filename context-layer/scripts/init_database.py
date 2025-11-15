#!/usr/bin/env python3
# init_database.py - Database initialization and setup script

import os
import sys
from dotenv import load_dotenv
from models import init_db, Base

load_dotenv()

def init_database():
    """Initialize the database and create all tables"""
    print("=" * 60)
    print("Context Layer API - Database Initialization")
    print("=" * 60)

    # Check for DATABASE_URL
    database_url = os.getenv('DATABASE_URL')

    if not database_url:
        print("\n❌ ERROR: DATABASE_URL environment variable not found")
        print("\nPlease set DATABASE_URL in your .env file:")
        print("  DATABASE_URL=postgresql://user:password@host:port/dbname")
        print("\nFor Vercel Postgres, get this from your Vercel dashboard.")
        sys.exit(1)

    # Handle Vercel Postgres URL format
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
        print("\n✓ Converted postgres:// to postgresql://")

    print(f"\n📊 Database URL: {database_url[:30]}...")

    try:
        print("\n🔧 Creating database engine...")
        engine, SessionLocal = init_db(database_url)

        print("✅ Database engine created successfully")

        print("\n📋 Creating tables...")
        Base.metadata.create_all(engine)

        print("✅ All tables created successfully")

        # Verify tables were created
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        print(f"\n✅ Successfully created {len(tables)} tables:")
        for table in tables:
            print(f"   - {table}")

        print("\n" + "=" * 60)
        print("Database initialization completed successfully!")
        print("=" * 60)
        print("\n📝 Next steps:")
        print("1. Add users to Google Cloud Console Test Users")
        print("2. Share OAuth URL with users: /api/auth/google")
        print("3. Approve API key requests: /api/admin/approve-key/<id>")
        print("\n")

    except Exception as e:
        print(f"\n❌ ERROR: Database initialization failed")
        print(f"   {str(e)}")
        print("\n💡 Troubleshooting:")
        print("   - Check DATABASE_URL is correct")
        print("   - Verify database exists and is accessible")
        print("   - Check network connectivity to database")
        print("   - Ensure PostgreSQL is running")
        sys.exit(1)


def check_database_status():
    """Check database connection and table status"""
    print("\n🔍 Checking database status...")

    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        print("❌ DATABASE_URL not set")
        return

    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)

    try:
        from sqlalchemy import create_engine, inspect
        engine = create_engine(database_url)

        # Test connection
        with engine.connect() as conn:
            print("✅ Database connection successful")

        # Check tables
        inspector = inspect(engine)
        tables = inspector.get_table_names()

        if tables:
            print(f"\n✅ Found {len(tables)} tables:")
            for table in tables:
                print(f"   - {table}")

            # Get row counts
            from models import User, DeveloperAPIKey, Meeting, APIUsageLog
            from sqlalchemy.orm import sessionmaker

            Session = sessionmaker(bind=engine)
            session = Session()

            print("\n📊 Table row counts:")
            print(f"   - Users: {session.query(User).count()}")
            print(f"   - API Keys: {session.query(DeveloperAPIKey).count()}")
            print(f"   - Meetings: {session.query(Meeting).count()}")
            print(f"   - Usage Logs: {session.query(APIUsageLog).count()}")

            session.close()
        else:
            print("\n⚠️  No tables found. Run with --init to create tables.")

    except Exception as e:
        print(f"❌ Database check failed: {str(e)}")


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--check':
        check_database_status()
    else:
        init_database()
