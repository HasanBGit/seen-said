---
name: database-changes
description: "Use before adding a model, a field or a migration: reuse what exists, new migration files only, no cross-module foreign keys, no destructive migration without asking."
---

# Database changes

Keep the schema small. Fewer tables, fewer columns, fewer indexes. A new table is the last choice. The local database (SQLite in dev) is yours to change. What reaches a hosted database is a migration file the owner applies (skill `guardrails`).

## Step 1. Find what already exists

1. Read the module's `models.py` and the newest files in its `migrations/`.
2. Check whether another module already holds this fact. One fact lives in one module.
3. Read the module's serializers and selectors. They show which fields are used.

**Check:** you can name the closest existing model and say why it does or does not fit.

## Step 2. Fit it into what exists

Go down the list and stop at the first that works:

1. An existing field as it is.
2. A new row of an existing model (a `kind` or `status` field, not a new table).
3. A nullable field on an existing model, if it has the same lifecycle and is read with it.
4. A `JSONField` for sparse optional data that is read with the row and never filtered, sorted or joined on. If you filter on it, it is a column.
5. A new model, only when it has its own identity, many rows per parent, and is queried on its own.

## Step 3. Write the migration

1. Change `models.py`, then `cd backend && uv run python manage.py makemigrations <module> -n <what_it_does>`.
2. **New files only.** Never edit, reorder or delete an applied migration. Fix a mistake with a new migration.
3. Apply it to the local database: `uv run python manage.py migrate`. Run `uv run pytest -q` on the result.
4. Check an empty database too: delete `db.sqlite3` locally and run `migrate` from zero.
5. Run `uv run python manage.py makemigrations --check --dry-run`. It must report no changes.

## Rules

- **No cross-module foreign keys.** Store the other module's id as a plain field. See `django-modules`.
- **Additive first.** Add a nullable field, or a field with a default. Avoid a rename or a drop in the same release.
- **No destructive migration without asking.** `RemoveField`, `DeleteModel`, `RunSQL` that deletes, a type change that can lose data, or a data migration that rewrites reads: stop and ask the owner. Say what rows it touches.
- **Reads are append-only.** No migration updates or deletes submitted reads. A correction is a new row.
- **The catalogue version is stored on every read.** Do not change a frozen catalogue version through a migration. Add a new version file.
- **Constraints belong in the database.** Use `UniqueConstraint` for rules like one read per reader per scan and finding per catalogue version. Name them.
- **Indexes have a reason.** One per real query. Match filter columns, then sort.
- **No study data in migrations.** No scans, report text or reads. Seed data is synthetic and lives in a seed command, not a migration.

## In the pull request

Say so under the description, and answer:

```
Database change
What we need to store:
Existing models I checked, and why each does not fit:
Smallest change that works (field / row kind / JSONField / new model):
Does it touch existing rows? Which:
Who reads it, who writes it (module, role):
Can it ship without a change? What do we lose:
```

## What to report, not fix

Tell the owner when you see: a new model that duplicates an existing one, a model with two meanings, a `JSONField` that is filtered on, a query on an unindexed field of a big table, an unused index, two modules writing the same fact.
