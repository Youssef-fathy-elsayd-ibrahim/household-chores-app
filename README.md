<h1 align="center">
  Household Chores App
</h1>

<p align="center">
  <img
    src="assets/images/Household_chores.png"
    alt="Egyptian E-commerce Product Intelligence Collector - Project Cover"
    width="700"
  />
</p>


A Django web app for managing shared household chores among family members.


## Disclaimer
- This project was intentionally created using AI development tools rather than being coded entirely by hand. GitHub Copilot and ChatGPT were used to assist with project planning, code generation, implementation, and testing as part of the AI Dev Tools Zoomcamp coursework.

## Features

- Create and assign one-time or recurring chores
- Track pending and completed chores
- Mark chores complete with completion history and points
- Create a household with parent and child roles
- Invite family members by email and invitation token
- Rotate unassigned chores between child members
- View progress, badges, and in-app notifications
- Manage chores and household data through Django admin
- Email/password signup and login

Google sign-in is planned but requires an OAuth provider package, Google client credentials, and callback configuration.

## Requirements

- Python 3.11 or newer
- Django 5.2.x

## Setup

From the project directory:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install "Django>=5.2,<5.3"
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open <http://127.0.0.1:8000/chores/> in a browser.

## Main URLs

| URL | Purpose |
| --- | --- |
| `/chores/` | View pending chores |
| `/chores/?status=completed` | View completed chores |
| `/chores/?status=all` | View all chores |
| `/chores/add/` | Create a chore |
| `/chores/progress/` | View badges, history, and notifications |
| `/chores/invite/` | Invite a family member |
| `/chores/signup/` | Create an account |
| `/accounts/login/` | Sign in |
| `/admin/` | Django administration |

## Recurring chores and reminders

Run this command periodically with Task Scheduler, cron, or another job runner:

```powershell
python manage.py generate_chore_data
```

It creates the next instances of overdue recurring chores and sends due reminders. In development, email messages are printed to the console because the project uses Django's console email backend.

## Development checks

```powershell
python manage.py check
python manage.py test chores
```

The SQLite database is stored in `db.sqlite3` for local development. Do not use the development secret key or console email backend in production.
