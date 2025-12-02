# Overview

This is a Flask-based donation management platform that enables users to create, manage, and contribute to fundraising projects. The application supports role-based access control with distinct user types: donors (donadores), coordinators (coordinadores), and administrators (admins). Users can register, login, browse projects, make donations, and track fundraising progress. The platform uses PostgreSQL for data persistence and implements security features including CSRF protection and password hashing.

## Database Setup Required

**IMPORTANT**: This application requires a PostgreSQL database to function fully. To set up the database:

1. **Create Database**: Open the Replit Database tool in the left sidebar and click "Create a database" to provision a PostgreSQL database. Replit will automatically set the required environment variables (PGHOST, PGUSER, PGPASSWORD, PGDATABASE, PGPORT).

2. **Initialize Schema**: After creating the database, run the initialization script to create tables and the default admin user:
   ```bash
   python scripts/init_db.py
   ```

3. **Verify**: The script will create six tables (roles, usuarios, proyectos, donaciones, gastos, categorias_gasto) and insert a default admin user.

**Default Admin Credentials** (created after running init_db.py): 
- Username: `admin`
- Password: `admin123`
- Email: `admin@gmail.com`

# Recent Changes

## Project Archiving & Expense Management (December 2, 2025)
- Added project archiving feature for coordinators and administrators
  - New database columns: archivado (boolean), archivado_en (timestamp), archivado_por (user FK)
  - Archived projects are hidden from public view but visible to authorized users
  - Donations are blocked on archived projects
  - Archive/unarchive buttons in coordinator panel
- Implemented comprehensive expense management system
  - New gastos table with category, description, amount, date, and receipt file fields
  - File upload support for receipts (PDF, JPG, PNG up to 5MB)
  - Budget validation (expenses cannot exceed project objective)
  - CRUD operations for expenses with proper authorization
  - Created templates: gastos/listar.html, gastos/crear.html, gastos/editar.html
- Updated coordinator panel with project management options (edit, view donations, view expenses, archive)
- Created ver-donaciones.html template for viewing project donations

## Frontend Redesign (December 2, 2025)
- Created comprehensive CSS design system (`static/css/main.css`) with 900+ lines
- Implemented purple gradient color palette (#DA18FE, #BE45FF, #9945FF, #5C26FF, #3126FF, #726BFF)
- Added dark/light mode toggle with smooth CSS transitions
- Created JavaScript file (`static/js/main.js`) for theme toggle and subtle animations
- Redesigned all templates with modern card-based layout and glassmorphism effects
- Updated authentication templates (login, register) with new design
- Updated admin, donador, and coordinador panel templates
- Created missing templates (proyectos/listar, detalle, donar; coordinador/crear-proyecto)
- Fixed URL routing inconsistencies to match Flask route definitions in app.py

## Replit Environment Setup (December 2, 2025)
- Configured Flask application to run in Replit environment on port 5000 with host 0.0.0.0
- Updated config.py to use Replit database environment variables (PGHOST, PGUSER, PGPASSWORD, PGDATABASE, PGPORT)
- Added ProductionConfig class for production deployment with DEBUG=False
- Modified app.py to dynamically load configuration based on FLASK_ENV environment variable
- Fixed import errors in model files (changed to relative imports)
- Fixed SQL issues in ModelProyecto and ModelDonacion (column mismatches, typos)
- Added missing methods: get_by_user, get_donaciones, update
- Moved error handlers outside if __name__ block for proper Gunicorn support
- Created .gitignore for Python projects
- Initialized database schema with tables: roles, usuarios, proyectos, donaciones
- Configured Gunicorn deployment with autoscale on port 5000
- Fixed 404 error handler template path from '404.html' to 'error/404.html'
- Installed Python 3.11 and all required dependencies from requirements.txt
- Set up Flask Application workflow with webview output on port 5000
- Configured deployment with Gunicorn using --bind=0.0.0.0:5000 and --reuse-port flags

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture

- **Template Engine**: Jinja2 templates with Bootstrap 5.3.8 for responsive UI
- **CSS Strategy**: Centralized design system in `static/css/main.css` with CSS custom properties for theming
- **Static Assets**: Centralized in `/static` directory for images, CSS, and JavaScript files
- **Design Pattern**: Template inheritance using a base template (`templates/base.html`) extended by role-specific views
- **Theme System**: Dark/light mode toggle with localStorage persistence and smooth CSS transitions
- **Color Palette**: Purple gradient (#DA18FE, #BE45FF, #9945FF, #5C26FF, #3126FF, #726BFF)
- **Animations**: Subtle fade-in, slide-up, and stagger effects via CSS and JavaScript

## Backend Architecture

- **Framework**: Flask web framework with modular controller structure
- **MVC Pattern**: 
  - Models: Entity classes (User, Proyecto, Donacion) with corresponding Model classes for database operations
  - Views: Jinja2 templates organized by role (admin, donador, coordinador)
  - Controllers: Separate controller modules per feature domain (auth, admin, donador, coordinador, proyecto, donacion)
- **Authentication**: Flask-Login for session management with UserMixin integration
- **Authorization**: Custom role-based decorator (`@rol_required`) supporting multiple roles per route
- **Security**: Flask-WTF for CSRF protection, Werkzeug for password hashing
- **Configuration**: Environment-based config (development/production) with database credentials loaded from environment variables

## Database Architecture

- **Database**: PostgreSQL with psycopg2 driver
- **Connection Management**: Manual connection handling via `get_db()` function - connections opened per request and explicitly closed
- **Query Pattern**: Raw SQL queries with parameterized statements to prevent SQL injection
- **Cursor Factory**: RealDictCursor for dictionary-based row access
- **Schema**: 
  - `roles` table for role definitions
  - `usuarios` table with foreign key to roles
  - `proyectos` table for fundraising projects (includes archivado, archivado_en, archivado_por columns)
  - `donaciones` table linking users to projects with donation amounts
  - `gastos` table for expense tracking with receipt file uploads
  - `categorias_gasto` table for expense category definitions
- **Database Initialization**: Script-based schema creation (`scripts/init_db.py`)

## Authentication & Authorization

- **User Model**: Custom User class implementing Flask-Login's UserMixin
- **Password Security**: Werkzeug's `generate_password_hash()` and `check_password_hash()`
- **Session Management**: Flask-Login's `login_user()`, `logout_user()`, and `@login_required` decorator
- **Role System**: Integer-based roles (1=Donador, 2=Admin, 3=Coordinador, 5=Disabled)
- **Access Control**: Custom `@rol_required` decorator supporting multiple roles and flexible type matching (int/string)
- **Login Flow**: Form-based authentication with redirect based on user role

## Application Structure

- **Routing**: Centralized URL rule registration in `app.py`
- **Error Handling**: Custom 404 error page template
- **Flash Messages**: Bootstrap alert integration for user feedback
- **CSRF Protection**: Enabled globally via CSRFProtect with token validation on forms

# External Dependencies

## Core Framework Dependencies

- **Flask**: Web application framework
- **Flask-Login**: User session management and authentication
- **Flask-WTF**: CSRF protection and form handling
- **Werkzeug**: Password hashing utilities

## Database

- **PostgreSQL**: Primary relational database
- **psycopg2-binary**: PostgreSQL adapter for Python with binary distribution
- **SQLAlchemy**: Listed in requirements but not actively used in current codebase

## Data Processing & Visualization

- **Pandas**: Data manipulation (listed but not used in visible code)
- **Matplotlib**: Chart generation (listed but not used in visible code)

## Deployment

- **Gunicorn**: WSGI HTTP server for production deployment

## UI Framework

- **Bootstrap 5.3.8**: CSS framework loaded via CDN

## Configuration Dependencies

- Database connection parameters sourced from environment variables:
  - `PGHOST`, `PGUSER`, `PGPASSWORD`, `PGDATABASE`, `PGPORT`
  - `FLASK_ENV` for environment selection
  - `SECRET_KEY` for session encryption