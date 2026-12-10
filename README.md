# TaskFlow — Django Overdue Scheduler

This Python/Django worker is responsible for automatically marking expired active tasks as overdue in the shared TaskFlow database. Laravel owns the schema and the REST API; Django does not create or migrate Laravel's tables.

## Stack

Django 5.2 LTS, Python 3.14, mysqlclient and python-dotenv. MySQL is the target database; local integration was tested.

## Local setup (Windows PowerShell)

First install and migrate the Laravel backend. Use the same database for this worker, with a separate restricted database account.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If `requirements.txt` is missing in the checkout, the required application dependencies are Django 5.2, mysqlclient and python-dotenv. Export and commit the actual dependency versions from the working virtual environment before submission.

Configure `.env`:

```dotenv
DJANGO_SECRET_KEY=<unique-secret>
DB_NAME=db_task_management_system
DB_USER=task_scheduler
DB_PASSWORD=<your-worker-password>
DB_HOST=127.0.0.1
DB_PORT=3306
```

The scheduler account should have only the permissions required to read task IDs, statuses, deadlines and update timestamps, and to update task status and update timestamps. Do not run Django schema migrations against the shared Laravel database.

## Run the worker

Dry run (no database changes):

```powershell
.\.venv\Scripts\python.exe manage.py mark_overdue_tasks --dry-run
```

Execute:

```powershell
.\.venv\Scripts\python.exe manage.py mark_overdue_tasks
```

Schedule this command every minute using Windows Task Scheduler locally or a production cron/scheduled worker. Configure the working directory, virtual environment and environment variables correctly. Example Linux cron entry (adapt paths to your host):

```cron
* * * * * cd /srv/task-management-schedule && /srv/task-management-schedule/.venv/bin/python manage.py mark_overdue_tasks
```

## Behavior

- Updates expired `PENDING` or `IN_PROGRESS` tasks to `OVERDUE` using a conditional database update.
- Does not alter `DONE`, `CLOSED` or already `OVERDUE` tasks.
- Repeated execution is idempotent. The shared database timestamps and deadline processing use UTC.
- Laravel enforces authorization and prevents an overdue task from returning to `IN_PROGRESS`. Only an administrator can close it through the API.

## Tests

```powershell
.\.venv\Scripts\python.exe manage.py test
```

## Smoke test

1. In the React app, sign in as admin and create a task assigned to a regular user with a deadline a few minutes in the future.
2. Leave the task pending and let the scheduled worker run after expiry.
3. Refresh the task list and verify the status becomes `OVERDUE` without manual database modification.
4. Verify it cannot be restarted and only an administrator can close it.
