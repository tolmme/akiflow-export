# Akiflow Data Export Tool

Export your tasks, lists, tags, and other data from [Akiflow](https://akiflow.com) to JSON files.

**Why?** Akiflow doesn't provide a native data export feature. This tool extracts data directly from the local IndexedDB cache, giving you full access to your tasks and metadata.

## What You Get

| Data | Description |
|------|-------------|
| **tasks** | All your tasks with titles, dates, descriptions, recurrence rules, status |
| **lists** | Your lists/projects |
| **tags** | All tags |
| **timeSlots** | Calendar time blocks |
| **contacts** | Synced contacts |
| **accounts** | Connected accounts (Google, etc.) |

## Requirements

- **macOS** (tested on macOS 14+)
- **Python 3.9+**
- **Akiflow desktop app** installed with data synced
- ~50MB free disk space

## Quick Start

### 1. Install dependencies

```bash
# Install leveldb (required for ccl_chromium_reader)
brew install leveldb

# Install Python package
pip install ccl_chromium_reader
```

### 2. Run the export script

```bash
python export_akiflow.py
```

### 3. Find your data

Exported JSON files will be in the `./export/` directory:
- `tasks.json` — All your tasks
- `lists.json` — Lists/projects
- `tags.json` — Tags
- `timeSlots.json` — Time blocks
- `contacts.json` — Contacts
- `accounts.json` — Connected accounts

## Manual Export (Step by Step)

If you prefer to understand what's happening:

```python
import ccl_chromium_reader.ccl_chromium_indexeddb as idb
import json
from datetime import datetime

# Path to Akiflow IndexedDB (macOS)
AKIFLOW_DB = "~/Library/Application Support/Akiflow/IndexedDB/file__0.indexeddb.leveldb"
folder = os.path.expanduser(AKIFLOW_DB)

# Open database
db_wrapper = idb.WrappedIndexDB(folder)

# Find user data database
for db_id in db_wrapper.database_ids:
    if db_id.name == 'akiflow_user_data':
        db = db_wrapper[db_id]

        # Export tasks
        tasks_store = db.get_object_store_by_name('tasks')
        tasks = [record.value for record in tasks_store.iterate_records()]

        with open('tasks.json', 'w') as f:
            json.dump(tasks, f, indent=2, default=str)

        print(f"Exported {len(tasks)} tasks")
```

## Data Structure

### Task Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | Unique task ID (UUID) |
| `title` | string | Task title |
| `description` | string | Task description/notes |
| `date` | string | Scheduled date (YYYY-MM-DD) |
| `datetime` | string | Scheduled datetime (ISO 8601) |
| `datetime_tz` | string | Timezone (e.g., "Europe/Moscow") |
| `duration` | number | Duration in seconds |
| `status` | number | Task status (see below) |
| `listId` | string | List/project UUID |
| `tags_ids` | array | Array of tag UUIDs |
| `priority` | number | Priority level |
| `recurrence` | array | RRULE recurrence rules |
| `done` | boolean | Completion flag |
| `done_at` | string | Completion datetime |
| `deleted_at` | string | Deletion datetime (soft delete) |

### Status Values

| Status | Meaning |
|--------|---------|
| 1 | Pending/Inbox |
| 2 | Completed |
| 7 | Unknown |
| 10 | Scheduled/Active |
| 11 | Unknown |

### List Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | string | List UUID |
| `title` | string | List name |
| `color` | string | List color |
| `sorting` | number | Sort order |

## Paths by OS

| OS | IndexedDB Path |
|----|----------------|
| **macOS** | `~/Library/Application Support/Akiflow/IndexedDB/file__0.indexeddb.leveldb` |
| **Windows** | `%APPDATA%/Akiflow/IndexedDB/file__0.indexeddb.leveldb` |
| **Linux** | `~/.config/Akiflow/IndexedDB/file__0.indexeddb.leveldb` |

## Troubleshooting

### "Module not found: ccl_chromium_reader"

Make sure leveldb is installed first:
```bash
brew install leveldb
pip install ccl_chromium_reader
```

### "No such file or directory"

1. Make sure Akiflow desktop app is installed
2. Open Akiflow and let it sync
3. Check the IndexedDB path exists:
```bash
ls -la ~/Library/Application\ Support/Akiflow/IndexedDB/
```

### "Database is locked"

Close the Akiflow app before running the export.

### Empty export

Open Akiflow app, wait for sync to complete, then try again.

## Migration to Other Apps

This export gives you raw JSON data. To migrate to another task manager:

- **Todoist**: Use their CSV import, convert JSON → CSV
- **TickTick**: Use their import feature
- **Notion**: Import JSON directly or convert to CSV
- **Things 3**: Use AppleScript or third-party tools

## Contributing

Found a bug or want to add support for Windows/Linux? PRs welcome!

## License

MIT License - do whatever you want with this code.

## Disclaimer

This tool reads local cached data from the Akiflow Electron app. It does not interact with Akiflow's servers or API. Use at your own risk. Not affiliated with Akiflow Inc.

---

**Credits**: Uses [ccl_chromium_reader](https://github.com/cclgroupltd/ccl_chromium_reader) for IndexedDB parsing.
