A full-stack web application that helps users organize job applications, track each application’s progress, and understand their job-search activity through a clear dashboard.

The application includes secure account registration and login, a personal profile, application management, job-search charts, password recovery, and automatic job-detail extraction from supported job pages.

##Live Link: https://job-application-tracker-kappa-red.vercel.app/

## Screenshot Gallery

<img width="1345" height="593" alt="Job Application Tracker Homepage" src="https://github.com/user-attachments/assets/d13c0314-020d-433f-b2d9-43eba5fdad1a" />
<img width="1367" height="836" alt="screencapture-job-application-tracker-kappa-red-vercel-app-EditProfile-2026-11-28-14_26_09" src="https://github.com/user-attachments/assets/792c7ed7-7b4e-43fa-ab82-5cd81ab0b4f1" /># Job Application Tracker
<img width="1354" height="591" alt="Job Application Tracker page 2" src="https://github.com/user-attachments/assets/fc3da608-607b-4e8c-850d-fae8ebe944bf" />
<img width="1346" height="574" alt="Job Application Tracker page 3" src="https://github.com/user-attachments/assets/9c94f98f-3f13-4d26-8db2-5f76a9be32c7" />
- <img width="1350" height="538" alt="Job Application Tracker page 4" src="https://github.com/user-attachments/assets/7014a4a7-8304-45df-b352-e836ef29f27b" />
- <img width="1350" height="538" alt="Job Application Tracker page 4" src="https://github.com/user-attachments/assets/7014a4a7-8304-45df-b352-e836ef29f27b" />
<img width="1367" height="761" alt="screencapture-job-application-tracker-kappa-red-vercel-app-ViewApplication-2026-11-28-14_25_31" src="https://github.com/user-attachments/assets/d3c79026-1d6d-4b17-996a-49bf6299e70b" />
<img width="1367" height="593" alt="screencapture-job-application-tracker-kappa-red-vercel-app-Signup-2026-11-28-14_28_10" src="https://github.com/user-attachments/assets/4696f114-ba48-4e9b-ab39-d27a8f5a018e" />
<img width="1367" height="593" alt="screencapture-job-application-tracker-kappa-red-vercel-app-Login-2026-11-28-14_27_54" src="https://github.com/user-attachments/assets/79892d40-075c-4d87-b2a1-439834229b96" />
<img width="1367" height="593" alt="screencapture-job-application-tracker-kappa-red-vercel-app-forgot-password-2026-11-28-14_28_37" src="https://github.com/user-attachments/assets/4bfdf143-fbf2-4f82-a087-b299d25a1a89" />
<img width="1367" height="1152" alt="screencapture-job-application-tracker-kappa-red-vercel-app-AddApplication-2026-11-28-14_23_49" src="https://github.com/user-attachments/assets/915c4896-a279-43a9-96a0-6f246dd449f3" />
<img width="1367" height="1781" alt="screencapture-job-application-tracker-kappa-red-vercel-app-2026-11-28-14_26_56" src="https://github.com/user-attachments/assets/0c7a8652-4d60-41d5-9137-a27aa2ca9674" />
<img width="1367" height="1781" alt="screencapture-job-application-tracker-kappa-red-vercel-app-2026-11-28-14_26_34" src="https://github.com/user-attachments/assets/f5051742-f5fb-4b14-bcc9-9d5ee2063478" />



## Features

- Create a personal account and sign in securely!
- Reset a forgotten password through a secure email link
- Add, view, edit, and delete job applications
- Track application statuses: **Applied, Interview, Pending, Declined, or Offer**
- Search applications by job title and filter them by status
- Add the company, location, application date, job link, notes, and job description
- Paste a job URL to attempt automatic extraction of role details
- View a dashboard with:
  - Total applications
  - Status totals
  - Applications by status
  - Applications over time
  - Most recent applications
- Create or update a personal profile and profile image
- Use light or dark mode
- Keep application and profile data private to the logged-in user

## Technology Stack

### Frontend

- React 19
- Vite
- React Router
- Recharts
- React Hot Toast
- Plain CSS

### Backend

- Python
- Django 5
- Django REST Framework
- Simple JWT authentication
- PostgreSQL

### Supporting Services

- Cloudinary for profile image storage
- Google Gemini for AI-assisted job-detail extraction
- Gmail SMTP for password reset emails
- Render for backend hosting
- Vercel for frontend hosting

## Prerequisites

Before setting up the project, install:

- Node.js 18 or newer
- Python 3.11 or newer
- PostgreSQL
- A Cloudinary account
- A Google Gemini API key
- A Gmail account or other SMTP email service

## Local Setup

### 1. Download the project

```bash
git clone https://github.com/Favour-py/Job-Application-Tracker.git
cd "Job-Application-Tracker"
```

### 2. Set up PostgreSQL

Create a PostgreSQL database named `jobtracker`, for example:

```sql
CREATE DATABASE jobtracker;
```

The default database username is `postgres`. Update the environment variables below if your PostgreSQL credentials are different.

### 3. Configure the backend

From the project root, create and activate a Python environment:

```powershell
cd Backend
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
```

Create `Backend/.env` and add the following values:

```env
DJANGO_SECRET_KEY=replace-with-a-secure-random-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173

DB_NAME=jobtracker
DB_USER=postgres
DB_PASSWORD=your-postgres-password
DB_HOST=localhost
DB_PORT=5432

GEMINI_API_KEY=your-gemini-api-key

CLOUDINARY_CLOUD_NAME=your-cloud-name
CLOUDINARY_API_KEY=your-cloudinary-api-key
CLOUDINARY_API_SECRET=your-cloudinary-api-secret

EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-email-app-password
FRONTEND_URL=http://localhost:5173
```

Apply the database migrations:

```powershell
python manage.py migrate
```

Start the backend server:

```powershell
python manage.py runserver
```

The backend will run at `http://localhost:8000`.

### 4. Configure the frontend

Open a new terminal at the project root and install the frontend packages:

```powershell
npm install
```

Create `.env` in the project root and add:

```env
VITE_API_URL=http://localhost:8000
```

Start the frontend:

```powershell
npm run dev
```

Open `http://localhost:5173` in a browser.

## Environment Notes

- `.env` files contain private values and should not be committed to Git.
- `GEMINI_API_KEY` is used for automatic job-detail extraction.
- Cloudinary settings are required to upload profile images.
- Email settings are required for password reset emails.
- PostgreSQL must be running before starting the Django backend.

## Useful Commands

### Frontend

```powershell
npm run dev
npm run build
npm run lint
npm run preview
```

### Backend

```powershell
python manage.py runserver
python manage.py migrate
python manage.py makemigrations
python manage.py createsuperuser
```

## API Documentation

When the backend is running locally, interactive Swagger documentation is available at:

```text
http://localhost:8000/swagger/
```

The API base URL is:

```text
http://localhost:8000/api/
```

Main endpoint groups include:

- `/api/register/` — create an account
- `/api/login/` — log in and receive an access token
- `/api/refresh/` — refresh an expired access token
- `/api/logout/` — end the current session
- `/api/password-reset/` — request a password reset email
- `/api/password-reset-confirm/` — confirm a password reset
- `/api/applications/` — create or list job applications
- `/api/applications/<id>/` — view, update, or delete one application
- `/api/profiles/` — create or update a user profile
- `/api/extract-job/` — extract details from a public job URL

## Running in Two Terminals

Keep two terminals open while developing:

1. In the backend terminal, activate `Backend/env` and run `python manage.py runserver` from the `Backend` folder.
2. In the frontend terminal, stay in the project root and run `npm run dev`.

After both servers start, open `http://localhost:5173`. If the backend or PostgreSQL database stops, the frontend cannot load or save account data.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.


