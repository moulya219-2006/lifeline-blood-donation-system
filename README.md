# LifeLine Cloud — Blood Donation Management System

A full-stack, dashboard-style Blood Donation Management System built with **Python Flask, SQLAlchemy, MySQL, HTML, CSS, Bootstrap and Chart.js**. It is suitable as a cloud-computing academic project and includes Docker packaging plus a GitHub Actions CI workflow.

## Included features
1. Donor registration with age, contact, blood group, city, availability and last donation date.
2. Donor directory search/filter by blood group, city, name, phone or email.
3. Donor management: edit and delete donor profiles.
4. Blood request submission with patient, blood group, units, hospital, city, contact, required date, urgency and notes.
5. Request tracking with Pending, In Progress, Fulfilled and Cancelled statuses.
6. Donation history: add and view donor donation records, units, date, location and notes.
7. Dashboard with KPI cards, blood-group chart, donation activity chart, recent requests and quick actions.
8. Export donor directory as CSV.
9. SQLite quick-start for local execution and MySQL support for cloud/deployment.
10. Docker Compose (Flask + MySQL) and GitHub Actions CI workflow.

> Demo data: A few sample donors are inserted automatically into an empty database so the dashboard is not blank on first run. Remove them from the donor directory if you want to start with an empty dataset.

## Suggested input formats

### Donor registration
- Full name: text
- Age: number (18–65)
- Gender: dropdown (Female / Male / Other)
- Blood group: dropdown (A+, A-, B+, B-, AB+, AB-, O+, O-)
- Phone: text / mobile number
- Email: email (optional)
- City: text
- Last donation date: date (optional)
- Availability: dropdown (Available for contact / Currently unavailable)

### Blood request
- Patient name: text
- Required blood group: dropdown
- Units required: number (1–20)
- Hospital / clinic: text
- City: text
- Contact number: text
- Required by: date (today or future)
- Urgency: dropdown (Normal / Urgent / Critical)
- Additional notes: optional text

### Donation history
- Registered donor: dropdown populated from donor records
- Donation date: date (not future)
- Units donated: decimal (0.5–2)
- Donation centre / location: text
- Notes: optional text

## Option A — Run in VS Code (easiest; SQLite)
Python 3.10+ is required. MySQL is NOT required for this local quick start.

1. Extract the ZIP.
2. Open the `Cloud_Blood_Donation_System` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```
5. Activate it on Windows PowerShell:
   ```powershell
   .venv\Scripts\Activate.ps1
   ```
   If PowerShell blocks activation, use Command Prompt:
   ```bat
   .venv\Scripts\activate
   ```
6. Install packages:
   ```bash
   python -m pip install -r requirements.txt
   ```
7. Start the app:
   ```bash
   python run.py
   ```
8. Open `http://127.0.0.1:5000` in your browser.

SQLite database is created automatically in the Flask `instance` folder.

## Option B — Run with MySQL locally
1. Start MySQL Server.
2. Create the database:
   ```sql
   CREATE DATABASE blood_donation_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
3. Copy `.env.example` to `.env`.
4. Set a database URL in `.env`, replacing the username/password:
   ```env
   SECRET_KEY=use-a-long-random-secret
   DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/blood_donation_db
   ```
5. Run:
   ```bash
   python -m pip install -r requirements.txt
   python run.py
   ```

## Option C — Run with Docker (cloud-computing demonstration)
Install Docker Desktop and start it. From the project folder run:
```bash
docker compose up --build
```
Open `http://localhost:5000`. The Compose file starts the Flask app and MySQL 8.4 with a persistent database volume. Stop with `Ctrl+C`; remove containers with `docker compose down`. To also delete database data, use `docker compose down -v`.

**Important:** The Compose credentials are demo-only. Change the passwords and `SECRET_KEY` before any real deployment.

## CI/CD workflow
The included `.github/workflows/ci.yml` runs Python dependency installation, syntax compilation and pytest on pushes and pull requests to GitHub. For a college demo, you can show the workflow as the automated validation stage. A full cloud deployment step requires a hosting provider and deployment secrets; those are intentionally not fabricated or embedded.

## Project structure
```text
Cloud_Blood_Donation_System/
├── app/
│   ├── __init__.py
│   ├── models.py
│   ├── routes.py
│   ├── templates/
│   └── static/
│       ├── css/style.css
│       └── js/app.js
├── tests/
├── .github/workflows/ci.yml
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── run.py
```

## Notes
- The project uses SQLAlchemy models, so the schema is created automatically on startup.
- Local SQLite is intended for a quick VS Code run; use MySQL or Docker Compose to demonstrate the database layer for cloud computing.
- This is an academic demo, not a production medical system. Before real-world use, add authentication and role permissions, CSRF protection, audit logging, encrypted transport, privacy controls, backups, and professional donor eligibility/medical screening workflows.

\n## Optional dashboard demo data\nRun `python seed_demo.py` to add fictional sample records for a populated preview. It only runs when the donor table is empty. These are fake contacts; never use them for real blood requests.\n\nOpen the inner `Cloud_Blood_Donation_System` folder in VS Code (the folder containing `requirements.txt` and `run.py`). SQLite is used by default, so MySQL is not required for your first local run. The project is an academic demonstration, not a clinical blood-bank system.\n
LifeLine Cloud Deployment Verified.
