# Hiron Job Web Application

A Django-based job portal application that connects job seekers with recruiters.

## Features

- User authentication and registration
- Job seeker profiles and applications
- Recruiter profiles and job postings
- Admin panel for managing users and jobs
- REST API support

## Setup

1. Clone the repository
2. Create a virtual environment: `python -m venv venv`
3. Activate the virtual environment: `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Run migrations: `python manage.py migrate`
6. Create a superuser: `python manage.py createsuperuser`
7. Run the server: `python manage.py runserver`

## Project Structure

- `accounts/`: User authentication and custom user model
- `adminpanel/`: Admin interface for managing the application
- `jobseeker/`: Job seeker functionality
- `recruiter/`: Recruiter functionality
- `main/`: Main application views
- `applications/`: Job application management
- `resumes/`: Resume handling

## Contributing

Please read the contributing guidelines before making changes.