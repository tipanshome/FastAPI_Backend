# FastAPI Auth Backend

Backend for the Angular login/signup system. Handles user registration, login, and
authentication using JWT tokens stored in `httpOnly` cookies, with PostgreSQL as the
database.

## Tech Stack

- **FastAPI** – web framework
- **SQLAlchemy** – ORM
- **PostgreSQL** – database
- **passlib (bcrypt)** – password hashing
- **python-jose** – JWT creation/verification
- **python-dotenv** – environment variable management

## Project Structure

```
FasAPI_Backend/
├── main.py          # FastAPI app + routes (/signup, /login, /logout, /me)
├── database.py       # Database connection/session setup
├── models.py           # SQLAlchemy User model
├── schemas.py            # Pydantic request/response models
├── auth.py                  # Password hashing + JWT logic
├── .env.example                # Template for required environment variables
└── requirements.txt              # Python dependencies
```

## Prerequisites

- Python 3.10+
- PostgreSQL installed and running locally

## Setup Instructions

### 1. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create the PostgreSQL database and table

Create a database (any name you like), then run this SQL inside it:

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    mobile_number VARCHAR(15) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 4. Set up environment variables

Copy the example file and fill in your own values:

```bash
cp .env.example .env        # Mac/Linux
copy .env.example .env      # Windows
```

Edit `.env`:

```
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/YOUR_DB_NAME
SECRET_KEY=YOUR_RANDOM_SECRET_KEY
```

Generate a random `SECRET_KEY` with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**Never commit your real `.env` file.** It's already excluded via `.gitignore`.

### 5. Run the server

```bash
uvicorn main:app --reload
```

Server runs at `http://127.0.0.1:8000`. Interactive API docs (Swagger UI) are available
at `http://127.0.0.1:8000/docs`.

## API Endpoints

| Method | Endpoint  | Description                                      | Auth required |
|--------|-----------|---------------------------------------------------|----------------|
| POST   | `/signup` | Register a new user                                | No             |
| POST   | `/login`  | Log in, sets `access_token` as an httpOnly cookie  | No             |
| POST   | `/logout` | Clears the `access_token` cookie                   | No             |
| GET    | `/me`     | Returns the currently logged-in user's info        | Yes (cookie)   |

### `/signup` request body

```json
{
  "first_name": "Tipan",
  "last_name": "Shome",
  "email": "tipan@example.com",
  "mobile_number": "9876543210",
  "password": "yourpassword"
}
```

### `/login` request body

```json
{
  "email": "tipan@example.com",
  "password": "yourpassword"
}
```

## Notes for Reviewers

- Passwords are hashed with bcrypt before storage — never stored in plain text.
- JWT tokens are signed with `SECRET_KEY` and sent as `httpOnly` cookies, so they
  can't be accessed via JavaScript on the frontend (protects against XSS token theft).
- CORS is currently configured to allow only `http://localhost:4200` (the Angular dev
  server). Update `allow_origins` in `main.py` before deploying elsewhere.
- `.env` and `venv/` are excluded from version control — see `.env.example` for the
  required variables.
