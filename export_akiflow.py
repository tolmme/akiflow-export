#!/usr/bin/env python3
"""
Akiflow Data Export Tool

Exports all data from Akiflow desktop app's local IndexedDB cache to JSON files.

Usage:
    python export_akiflow.py [--output-dir ./export]

Requirements:
    - macOS/Windows/Linux
    - Python 3.9+
    - pip install ccl_chromium_reader
    - brew install leveldb (macOS)
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path


def get_akiflow_db_path() -> str:
    """Get the Akiflow IndexedDB path based on the current OS."""
    if sys.platform == "darwin":  # macOS
        return os.path.expanduser(
            "~/Library/Application Support/Akiflow/IndexedDB/file__0.indexeddb.leveldb"
        )
    elif sys.platform == "win32":  # Windows
        return os.path.join(
            os.environ.get("APPDATA", ""),
            "Akiflow/IndexedDB/file__0.indexeddb.leveldb"
        )
    else:  # Linux
        return os.path.expanduser(
            "~/.config/Akiflow/IndexedDB/file__0.indexeddb.leveldb"
        )


def json_serializer(obj):
    """Custom JSON serializer for objects not serializable by default."""
    if isinstance(obj, datetime):
        return obj.isoformat()
    if isinstance(obj, bytes):
        return obj.decode("utf-8", errors="replace")
    return str(obj)


def export_akiflow(db_path: str, output_dir: str) -> dict:
    """
    Export all data from Akiflow IndexedDB.

    Args:
        db_path: Path to Akiflow IndexedDB leveldb folder
        output_dir: Directory to save exported JSON files

    Returns:
        Dictionary with export statistics
    """
    try:
        import ccl_chromium_reader.ccl_chromium_indexeddb as idb
    except ImportError:
        print("Error: ccl_chromium_reader not installed.")
        print("Install it with: pip install ccl_chromium_reader")
        print("You may also need: brew install leveldb (macOS)")
        sys.exit(1)

    # Verify path exists
    if not os.path.exists(db_path):
        print(f"Error: Akiflow database not found at: {db_path}")
        print("\nMake sure:")
        print("  1. Akiflow desktop app is installed")
        print("  2. You have opened Akiflow at least once")
        print("  3. Data has synced")
        sys.exit(1)

    # Create output directory
    os.makedirs(output_dir, exist_ok=True)

    print(f"Opening database: {db_path}")
    db_wrapper = idb.WrappedIndexDB(db_path)

    stats = {}

    # Find akiflow_user_data database
    user_data_db = None
    for db_id in db_wrapper.database_ids:
        if db_id.name == "akiflow_user_data":
            user_data_db = db_wrapper[db_id]
            break

    if not user_data_db:
        print("Error: Could not find akiflow_user_data database")
        print("Available databases:", [d.name for d in db_wrapper.database_ids])
        sys.exit(1)

    print(f"Found database with {user_data_db.object_store_count} object stores")
    print()

    # Export each object store
    stores_to_export = ["tasks", "lists", "tags", "timeSlots", "contacts", "accounts"]

    for store_name in stores_to_export:
        try:
            store = user_data_db.get_object_store_by_name(store_name)
        except KeyError:
            print(f"  Skipping {store_name}: not found")
            continue

        records = []
        for record in store.iterate_records():
            try:
                records.append(record.value)
            except Exception as e:
                # Skip malformed records
                continue

        output_file = os.path.join(output_dir, f"{store_name}.json")
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2, default=json_serializer, ensure_ascii=False)

        stats[store_name] = len(records)
        print(f"  {store_name}: {len(records)} records -> {output_file}")

    db_wrapper.close()

    return stats


def print_summary(stats: dict, output_dir: str):
    """Print export summary."""
    print()
    print("=" * 50)
    print("EXPORT COMPLETE")
    print("=" * 50)
    print()

    total = sum(stats.values())
    print(f"Total records exported: {total}")
    print()

    for store, count in sorted(stats.items(), key=lambda x: -x[1]):
        print(f"  {store}: {count}")

    print()
    print(f"Files saved to: {os.path.abspath(output_dir)}")
    print()

    # Show task statistics if available
    tasks_file = os.path.join(output_dir, "tasks.json")
    if os.path.exists(tasks_file):
        with open(tasks_file, "r") as f:
            tasks = json.load(f)

        # Count by status
        statuses = {}
        for task in tasks:
            if isinstance(task, dict):
                status = task.get("status")
                statuses[status] = statuses.get(status, 0) + 1

        print("Task status breakdown:")
        status_names = {1: "Pending", 2: "Completed", 10: "Scheduled"}
        for status, count in sorted(statuses.items(), key=lambda x: -x[1]):
            name = status_names.get(status, f"Unknown ({status})")
            print(f"  {name}: {count}")


def main():
    parser = argparse.ArgumentParser(
        description="Export data from Akiflow desktop app to JSON files"
    )
    parser.add_argument(
        "--db-path",
        help="Custom path to Akiflow IndexedDB (auto-detected by default)",
        default=None
    )
    parser.add_argument(
        "--output-dir", "-o",
        help="Output directory for JSON files (default: ./export)",
        default="./export"
    )

    args = parser.parse_args()

    db_path = args.db_path or get_akiflow_db_path()

    print()
    print("Akiflow Data Export Tool")
    print("========================")
    print()

    stats = export_akiflow(db_path, args.output_dir)
    print_summary(stats, args.output_dir)


if __name__ == "__main__":
    main()
