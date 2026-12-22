# TaskFlow

A task manager with accounts, projects, priorities, due dates and search.
Built with FastAPI, SQLAlchemy, JWT login and a plain HTML/JS frontend.

## Run locally (Windows PowerShell)

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000 (the app) or http://127.0.0.1:8000/docs (API docs).
Create an account on the first screen, then add projects and tasks.

## Structure

    app/
      main.py        app setup, serves the frontend
      database.py    database connection
      models.py      tables: User, Project, Task
      schemas.py     request/response validation
      security.py    password hashing, JWT, current user
      routers/       auth.py, projects.py, tasks.py
    static/index.html   the frontend

## Deploy on Render (one service, frontend included)

1. Push to GitHub (.env and venv are ignored).
2. Render: New > PostgreSQL. Copy the Internal Database URL.
3. Render: New > Web Service from the repo.
   - Build: `pip install -r requirements.txt`
   - Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Environment: `DATABASE_URL` = the URL you copied,
     `SECRET_KEY` = a long random string (e.g. run `python -c "import secrets; print(secrets.token_hex(32))"`).
4. Open your Render URL. No frontend changes needed, because the page and API share one address.
