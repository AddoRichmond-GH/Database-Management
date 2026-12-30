# Addo Mart — Database Management System

Addo Mart is a Flask and MySQL application developed as a supermarket management and database coursework project. It combines a web interface with database-backed operations for common retail records and customer-facing workflows.

## Overview

The application connects to an existing MySQL database and provides a browser-based interface for managing records. The project includes login and customer registration, a storefront, order-related pages, and administrative data-management views.

## Managed Data

The application includes schema definitions and management views for:

- Customer information
- Employees
- Suppliers
- Products
- Orders
- Order details

The schema module also supports reading table metadata from MySQL for tables outside the predefined list.

## Technology Stack

- Python
- Flask
- MySQL Connector/Python
- MySQL
- HTML and CSS templates
- Werkzeug password hashing
- python-dotenv for local environment configuration

## Repository Structure

```text
Database-Management/
├── app.py              # Flask routes, authentication and management UI
├── database.py         # MySQL connection and initialization
├── models.py           # Known table metadata and relationship definitions
├── requirements.txt
├── .env.example
├── static/             # Images and stylesheets
├── templates/          # Login, registration, storefront and management pages
└── README.md
```

## Local Setup

### 1. Requirements

- Python 3.10+
- MySQL Server
- The existing `Addo_Mart_db` database and its application tables

### 2. Install

```bash
git clone https://github.com/AddoRichmond-GH/Database-Management.git
cd Database-Management
python -m venv .venv
```

Activate the environment and install dependencies:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Environment

Copy `.env.example` to `.env` and replace every placeholder:

```bash
cp .env.example .env
```

Configure `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`, `FLASK_SECRET_KEY`, and `INITIAL_ADMIN_PASSWORD`. Use a unique random Flask secret and a strong administrator password of at least 12 characters. Never commit `.env`.

### 4. Back Up and Run

Before the first run against an existing database, create a backup:

```bash
mysqldump -u YOUR_MYSQL_USER -p Addo_Mart_db > backup-before-auth-migration.sql
```

Then start the application:

```bash
python app.py
```

The startup initialization creates the login table if needed, upgrades legacy plaintext login passwords to Werkzeug hashes, and provisions/resets the administrator using the local `INITIAL_ADMIN_PASSWORD` value. That environment value is applied at each startup, so keep it private and consistent. Existing MySQL application tables must already be present.

The development server normally listens on `http://127.0.0.1:5000`.

## Authentication and Security

- Login passwords are stored as Werkzeug password hashes.
- Legacy plaintext values in the login table are upgraded to password hashes during initialization.
- No built-in administrator password is embedded in the application source.
- Database connection values and Flask session secrets are read from environment configuration.
- Set `FLASK_DEBUG=0` outside local development.

If the old default administrator password was ever used, treat it as compromised and replace it with a unique value in your private `.env` file. Do not reuse passwords from other accounts.

## Project Status and Limitations

This is a learning/coursework application, not a production-ready retail platform. A fresh database setup, regression testing, role/authorization review, and validation of the password migration are required before real deployment. The application expects the existing Addo Mart database schema and does not create the entire supermarket database from scratch.

## Author

Richmond Addo — [GitHub](https://github.com/AddoRichmond-GH)
