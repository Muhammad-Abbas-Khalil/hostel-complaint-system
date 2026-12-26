# Hostel Complaint & Maintenance System

A web application where hostel students report maintenance problems and the
hostel admin tracks each one until it is resolved.

Cloud Computing group project by Abbas, Ariyan and Omar: automated deployment using DevOps and Microsoft Azure.

## Features

- **Accounts:** students register and log in; the admin account comes from environment variables
- **Complaints:** students submit a room number, issue type, priority and description, and see only their own complaints
- **Admin panel:** the admin sees every complaint and moves it from Pending to In Progress to Resolved
- **Dashboard:** complaint counts by status and by category

## Technologies

- Python and Flask
- SQLite
- HTML and CSS
- pytest

## Run it locally

You need Python 3.10 or newer and Git.

```
git clone <your-repository-url>
cd hostel-complaint-system
python -m venv venv
```

Activate the environment and create your settings file:

| Windows (Command Prompt) | macOS or Linux |
|---|---|
| `venv\Scripts\activate` | `source venv/bin/activate` |
| `copy .env.example .env` | `cp .env.example .env` |

Open `.env` and change the secret key and the admin password. Then run:

```
pip install -r requirements.txt
python run.py
```

Open http://127.0.0.1:5000 in your browser.

## Environment variables

| Name | Purpose |
|---|---|
| `SECRET_KEY` | Protects login sessions |
| `ADMIN_USERNAME` | Admin login name |
| `ADMIN_PASSWORD` | Admin password |
| `SEED_SAMPLE_DATA` | `true` adds five sample complaints to an empty database |
| `DATABASE_PATH` | Optional location of the SQLite file |
| `PORT` | Optional port for `python run.py`, 5000 by default |

## Run the tests

```
python -m pytest
```

## Project structure

```
app/
  auth.py          registration, login, roles
  complaints.py    student complaints
  admin.py         admin panel and status updates
  dashboard.py     counts by status and category
  db.py            tables, admin account, sample data
  templates/       HTML pages
  static/          CSS
tests/             automated tests
run.py             starts the app locally
```

`/health` returns the app's status and version. The pipelines use it to verify a deployment.

## Team

| Name | GitHub username | Contribution |
|---|---|---|
| Muhammad Abbas Khalil | Muhammad-Abbas-Khalil | Project setup, admin date column, merge conflict, merging pull requests |
| Muhammad Ariyan | Muhammad-Ariyan | Cleaning category and dashboard test |
| Omar Khan | omar7khan | Minimum description length and its test |
