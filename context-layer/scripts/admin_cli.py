#!/usr/bin/env python3
# admin_cli.py - Command-line tool for managing users and API keys

import os
import sys
import argparse
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

def get_session():
    """Get database session"""
    from models import init_db
    engine, SessionLocal = init_db()
    return SessionLocal()


def list_users(args):
    """List all users"""
    session = get_session()
    from models import User

    users = session.query(User).order_by(User.created_at.desc()).all()

    if not users:
        print("No users found.")
        return

    print("\n" + "=" * 100)
    print(f"{'Email':<40} {'Name':<20} {'Active':<10} {'Last Login':<20} {'Created':<15}")
    print("=" * 100)

    for user in users:
        active = "Yes" if user.is_active else "No"
        last_login = user.last_login.strftime("%Y-%m-%d %H:%M") if user.last_login else "Never"
        created = user.created_at.strftime("%Y-%m-%d")
        name = (user.name or "N/A")[:20]

        print(f"{user.email:<40} {name:<20} {active:<10} {last_login:<20} {created:<15}")

    print("=" * 100)
    print(f"Total users: {len(users)}\n")

    session.close()


def list_api_keys(args):
    """List all API keys"""
    session = get_session()
    from models import DeveloperAPIKey

    query = session.query(DeveloperAPIKey)

    if args.pending:
        query = query.filter(DeveloperAPIKey.approved_by_admin == False)
    elif args.active:
        query = query.filter(DeveloperAPIKey.is_active == True)

    keys = query.order_by(DeveloperAPIKey.created_at.desc()).all()

    if not keys:
        print("No API keys found.")
        return

    print("\n" + "=" * 130)
    print(f"{'ID':<15} {'Prefix':<15} {'Developer Email':<30} {'App Name':<20} {'Status':<15} {'Requests':<10} {'Created':<15}")
    print("=" * 130)

    for key in keys:
        key_id = key.id[:12] + "..."
        status = "Active" if key.is_active and key.approved_by_admin else "Pending" if not key.approved_by_admin else "Inactive"
        app_name = (key.app_name or "N/A")[:20]
        created = key.created_at.strftime("%Y-%m-%d")

        print(f"{key_id:<15} {key.api_key_prefix:<15} {key.developer_email:<30} {app_name:<20} {status:<15} {key.total_requests:<10} {created:<15}")

    print("=" * 130)
    print(f"Total API keys: {len(keys)}\n")

    session.close()


def approve_api_key(args):
    """Approve a pending API key"""
    session = get_session()
    from models import DeveloperAPIKey

    key = session.query(DeveloperAPIKey).filter_by(id=args.key_id).first()

    if not key:
        print(f"❌ API key not found: {args.key_id}")
        session.close()
        return

    if key.approved_by_admin:
        print(f"⚠️  API key already approved")
        print(f"   Developer: {key.developer_email}")
        print(f"   App: {key.app_name}")
        session.close()
        return

    print(f"\n📋 API Key Details:")
    print(f"   Developer: {key.developer_email}")
    print(f"   App: {key.app_name}")
    print(f"   Description: {key.app_description or 'N/A'}")
    print(f"   Requested: {key.created_at.strftime('%Y-%m-%d %H:%M')}")

    if not args.yes:
        confirm = input("\nApprove this API key? (yes/no): ")
        if confirm.lower() not in ['yes', 'y']:
            print("❌ Cancelled")
            session.close()
            return

    key.is_active = True
    key.approved_by_admin = True
    session.commit()

    print(f"\n✅ API key approved!")
    print(f"   Prefix: {key.api_key_prefix}")
    print(f"   Developer: {key.developer_email}")

    session.close()


def revoke_api_key(args):
    """Revoke an API key"""
    session = get_session()
    from models import DeveloperAPIKey

    key = session.query(DeveloperAPIKey).filter_by(id=args.key_id).first()

    if not key:
        print(f"❌ API key not found: {args.key_id}")
        session.close()
        return

    print(f"\n📋 API Key Details:")
    print(f"   Developer: {key.developer_email}")
    print(f"   App: {key.app_name}")
    print(f"   Total Requests: {key.total_requests}")

    if not args.yes:
        confirm = input("\nRevoke this API key? (yes/no): ")
        if confirm.lower() not in ['yes', 'y']:
            print("❌ Cancelled")
            session.close()
            return

    key.is_active = False
    session.commit()

    print(f"\n✅ API key revoked!")
    print(f"   Prefix: {key.api_key_prefix}")

    session.close()


def set_rate_limit(args):
    """Set rate limits for an API key"""
    session = get_session()
    from models import DeveloperAPIKey

    key = session.query(DeveloperAPIKey).filter_by(id=args.key_id).first()

    if not key:
        print(f"❌ API key not found: {args.key_id}")
        session.close()
        return

    print(f"\n📋 Current Rate Limits:")
    print(f"   Developer: {key.developer_email}")
    print(f"   Hourly: {key.rate_limit_per_hour} requests/hour")
    print(f"   Daily: {key.rate_limit_per_day} requests/day")

    if args.hourly:
        key.rate_limit_per_hour = args.hourly
    if args.daily:
        key.rate_limit_per_day = args.daily

    session.commit()

    print(f"\n✅ Rate limits updated!")
    print(f"   Hourly: {key.rate_limit_per_hour} requests/hour")
    print(f"   Daily: {key.rate_limit_per_day} requests/day")

    session.close()


def deactivate_user(args):
    """Deactivate a user"""
    session = get_session()
    from models import User

    user = session.query(User).filter_by(email=args.email).first()

    if not user:
        print(f"❌ User not found: {args.email}")
        session.close()
        return

    print(f"\n📋 User Details:")
    print(f"   Email: {user.email}")
    print(f"   Name: {user.name or 'N/A'}")
    print(f"   Created: {user.created_at.strftime('%Y-%m-%d')}")

    if not args.yes:
        confirm = input("\nDeactivate this user? (yes/no): ")
        if confirm.lower() not in ['yes', 'y']:
            print("❌ Cancelled")
            session.close()
            return

    user.is_active = False
    session.commit()

    print(f"\n✅ User deactivated: {user.email}")

    session.close()


def activate_user(args):
    """Activate a user"""
    session = get_session()
    from models import User

    user = session.query(User).filter_by(email=args.email).first()

    if not user:
        print(f"❌ User not found: {args.email}")
        session.close()
        return

    user.is_active = True
    session.commit()

    print(f"✅ User activated: {user.email}")

    session.close()


def show_stats(args):
    """Show API statistics"""
    session = get_session()
    from models import User, DeveloperAPIKey, Meeting, APIUsageLog

    print("\n" + "=" * 60)
    print("Context Layer API - Statistics")
    print("=" * 60)

    # User stats
    total_users = session.query(User).count()
    active_users = session.query(User).filter_by(is_active=True).count()
    users_logged_in_last_7_days = session.query(User).filter(
        User.last_login >= datetime.utcnow() - timedelta(days=7)
    ).count()

    print(f"\n👥 Users:")
    print(f"   Total: {total_users}")
    print(f"   Active: {active_users}")
    print(f"   Logged in (last 7 days): {users_logged_in_last_7_days}")

    # API Key stats
    total_keys = session.query(DeveloperAPIKey).count()
    approved_keys = session.query(DeveloperAPIKey).filter_by(approved_by_admin=True).count()
    active_keys = session.query(DeveloperAPIKey).filter_by(is_active=True).count()
    pending_keys = session.query(DeveloperAPIKey).filter_by(approved_by_admin=False).count()

    print(f"\n🔑 API Keys:")
    print(f"   Total: {total_keys}")
    print(f"   Approved: {approved_keys}")
    print(f"   Active: {active_keys}")
    print(f"   Pending: {pending_keys}")

    # Meeting stats
    total_meetings = session.query(Meeting).count()
    cached_meetings = session.query(Meeting).filter(
        Meeting.cache_expires_at >= datetime.utcnow()
    ).count()

    print(f"\n📅 Meetings:")
    print(f"   Total cached: {total_meetings}")
    print(f"   Valid cache: {cached_meetings}")
    if total_meetings > 0:
        cache_hit_rate = (cached_meetings / total_meetings) * 100
        print(f"   Cache hit rate: {cache_hit_rate:.1f}%")

    # Usage stats
    total_requests = session.query(APIUsageLog).count()
    requests_last_24h = session.query(APIUsageLog).filter(
        APIUsageLog.timestamp >= datetime.utcnow() - timedelta(days=1)
    ).count()
    requests_last_7d = session.query(APIUsageLog).filter(
        APIUsageLog.timestamp >= datetime.utcnow() - timedelta(days=7)
    ).count()

    print(f"\n📊 API Usage:")
    print(f"   Total requests: {total_requests}")
    print(f"   Last 24 hours: {requests_last_24h}")
    print(f"   Last 7 days: {requests_last_7d}")

    # Top API keys by usage
    top_keys = session.query(
        DeveloperAPIKey.developer_email,
        DeveloperAPIKey.app_name,
        DeveloperAPIKey.total_requests
    ).order_by(DeveloperAPIKey.total_requests.desc()).limit(5).all()

    if top_keys:
        print(f"\n🏆 Top 5 API Keys by Usage:")
        for i, (email, app, requests) in enumerate(top_keys, 1):
            print(f"   {i}. {app or 'N/A'} ({email}): {requests} requests")

    print("\n" + "=" * 60 + "\n")

    session.close()


def cleanup_old_data(args):
    """Clean up old cached data and logs"""
    session = get_session()
    from models import Meeting, APIUsageLog

    days = args.days or 30

    print(f"\n🧹 Cleaning up data older than {days} days...")

    # Delete old meetings
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    old_meetings = session.query(Meeting).filter(Meeting.created_at < cutoff_date).count()

    if old_meetings > 0:
        if not args.yes:
            confirm = input(f"Delete {old_meetings} old meeting records? (yes/no): ")
            if confirm.lower() not in ['yes', 'y']:
                print("❌ Cancelled")
                session.close()
                return

        session.query(Meeting).filter(Meeting.created_at < cutoff_date).delete()
        print(f"✅ Deleted {old_meetings} old meeting records")

    # Delete old usage logs
    old_logs = session.query(APIUsageLog).filter(APIUsageLog.timestamp < cutoff_date).count()

    if old_logs > 0:
        if not args.yes:
            confirm = input(f"Delete {old_logs} old usage log records? (yes/no): ")
            if confirm.lower() not in ['yes', 'y']:
                print("❌ Cancelled")
                session.close()
                return

        session.query(APIUsageLog).filter(APIUsageLog.timestamp < cutoff_date).delete()
        print(f"✅ Deleted {old_logs} old usage log records")

    session.commit()
    session.close()

    print("\n✅ Cleanup complete!")


def main():
    parser = argparse.ArgumentParser(
        description="Context Layer API - Admin CLI Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List all users
  python admin_cli.py users list

  # List pending API key requests
  python admin_cli.py keys list --pending

  # Approve an API key
  python admin_cli.py keys approve <key_id>

  # Set rate limits
  python admin_cli.py keys set-rate-limit <key_id> --hourly 500 --daily 5000

  # Show statistics
  python admin_cli.py stats

  # Clean up old data
  python admin_cli.py cleanup --days 30
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='Commands')

    # Users commands
    users_parser = subparsers.add_parser('users', help='Manage users')
    users_subparsers = users_parser.add_subparsers(dest='subcommand')

    users_list = users_subparsers.add_parser('list', help='List all users')
    users_list.set_defaults(func=list_users)

    users_deactivate = users_subparsers.add_parser('deactivate', help='Deactivate a user')
    users_deactivate.add_argument('email', help='User email')
    users_deactivate.add_argument('-y', '--yes', action='store_true', help='Skip confirmation')
    users_deactivate.set_defaults(func=deactivate_user)

    users_activate = users_subparsers.add_parser('activate', help='Activate a user')
    users_activate.add_argument('email', help='User email')
    users_activate.set_defaults(func=activate_user)

    # API Keys commands
    keys_parser = subparsers.add_parser('keys', help='Manage API keys')
    keys_subparsers = keys_parser.add_subparsers(dest='subcommand')

    keys_list = keys_subparsers.add_parser('list', help='List API keys')
    keys_list.add_argument('--pending', action='store_true', help='Show only pending keys')
    keys_list.add_argument('--active', action='store_true', help='Show only active keys')
    keys_list.set_defaults(func=list_api_keys)

    keys_approve = keys_subparsers.add_parser('approve', help='Approve an API key')
    keys_approve.add_argument('key_id', help='API key ID')
    keys_approve.add_argument('-y', '--yes', action='store_true', help='Skip confirmation')
    keys_approve.set_defaults(func=approve_api_key)

    keys_revoke = keys_subparsers.add_parser('revoke', help='Revoke an API key')
    keys_revoke.add_argument('key_id', help='API key ID')
    keys_revoke.add_argument('-y', '--yes', action='store_true', help='Skip confirmation')
    keys_revoke.set_defaults(func=revoke_api_key)

    keys_rate = keys_subparsers.add_parser('set-rate-limit', help='Set rate limits')
    keys_rate.add_argument('key_id', help='API key ID')
    keys_rate.add_argument('--hourly', type=int, help='Requests per hour')
    keys_rate.add_argument('--daily', type=int, help='Requests per day')
    keys_rate.set_defaults(func=set_rate_limit)

    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show statistics')
    stats_parser.set_defaults(func=show_stats)

    # Cleanup command
    cleanup_parser = subparsers.add_parser('cleanup', help='Clean up old data')
    cleanup_parser.add_argument('--days', type=int, default=30, help='Delete data older than N days')
    cleanup_parser.add_argument('-y', '--yes', action='store_true', help='Skip confirmation')
    cleanup_parser.set_defaults(func=cleanup_old_data)

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    if hasattr(args, 'func'):
        args.func(args)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
