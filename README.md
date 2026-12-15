# Money Tracker API

A Flask REST API for tracking personal income and expenses. Users can create an account, log in, and manage their transactions. Each user can only access their own transactions.

## Tech Stack

- **Python / Flask:** Backend framework
- **Flask-RESTful:** API routes
- **SQLite:** Database
- **Flask-SQLAlchemy:** Database management
- **Flask-Migrate:** Database migrations
- **Flask-Bcrypt:** Password hashing
- **Marshmallow:** Data validation
- **Faker:** Generating sample data

## Project Structure

```text
money-tracker-api/
├── Pipfile
├── Pipfile.lock
├── README.md
└── server/
    ├── app.py
    ├── config.py
    ├── models.py
    ├── schemas.py
    ├── seed.py
    └── migrations/
```

## Features

- Register a new account.
- Log in and log out using sessions.
- Check the current logged-in user.
- Create, view, update, and delete transactions.
- Label each transaction as `income` or `expense`.
- View transactions in pages.
- Restrict access to transactions belonging to other users.
- Hash passwords before storing them.

## Installation

1. Clone the repository:
   ```bash
   git clone [https://github.com/champezzz/money-tracker-api.git](https://github.com/champezzz/money-tracker-api.git)
   cd money-tracker-api
   ```

2. Install Pipenv if you don't have it:
   ```bash
   pip install pipenv
   ```

3. Install the project dependencies:
   ```bash
   pipenv install
   ```

4. Enter the virtual environment:
   ```bash
   pipenv shell
   ```

5. Navigate to the `server` directory:
   ```bash
   cd server
   ```

6. Set up the database:
   ```bash
   flask db upgrade
   ```

7. Seed the database with sample data:
   ```bash
   python seed.py
   ```
   The seeded user accounts use `password123` as their password.

## Running

From the `server` directory, start the application:

```bash
python app.py
```

The API runs on:

```
[http://127.0.0.1:5555](http://127.0.0.1:5555)
```

## API Endpoints

All endpoints except `/signup`, `/login`, and `/check_session` require an authenticated session.

| Method | Path | Login Required | Description |
| :--- | :--- | :---: | :--- |
| `POST` | `/signup` | No | Register a new user. |
| `POST` | `/login` | No | Log in with username and password. |
| `GET` | `/check_session` | No | Check the current user's session. |
| `DELETE` | `/logout` | Yes | Log out the current user. |
| `GET` | `/transactions` | Yes | Get the user's transactions. |
| `POST` | `/transactions` | Yes | Create a new transaction. |
| `PATCH` | `/transactions/<id>` | Yes | Update an existing transaction. |
| `DELETE` | `/transactions/<id>` | Yes | Delete a transaction. |

## Pagination

The `/transactions` endpoint supports pagination using query parameters.

Example:

```http
GET /transactions?page=1&per_page=10
```

- `page`: The page number.
- `per_page`: Number of transactions per page.

The response includes the transactions, current page, page size, total transactions, and total pages.

## Authentication

The API uses Flask sessions and cookies to keep users logged in. Passwords are hashed using Flask-Bcrypt, and users must be logged in before accessing protected endpoints.

Each transaction is associated with the user who created it. Users cannot view, update, or delete transactions belonging to other users.

## Author

Osteen Murimi ([@champezzz](https://github.com/champezzz))

## License

MIT