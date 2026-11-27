# Creative Studio - Design Platform

Django storefront for templates, scripts, courses, and magazine.

## Run on a New Machine (Local)

1. Install Python 3.11 or 3.12 and Git.
2. Clone the repository:
   git clone https://github.com/erfanmoosavian/design_platform.git
   cd design_platform
3. Create virtual environment and install packages:
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install --upgrade pip
   .\.venv\Scripts\python.exe -m pip install django django-jazzmin django-browser-reload pillow jdatetime
4. Prepare database and admin user:
   .\.venv\Scripts\python.exe manage.py makemigrations
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py createsuperuser
5. Start the server:
   .\.venv\Scripts\python.exe run.py
