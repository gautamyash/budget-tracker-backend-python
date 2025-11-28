# Budget Tracker Backend (Python/Django)

This is the Python/Django implementation of the Budget Tracker backend, designed to match the functionality of the previous Node.js/Express/MongoDB version.

## Setup Instructions

1.  **Prerequisites**: Ensure you have Python 3.8+ installed.

2.  **Create Virtual Environment**:
    ```bash
    python -m venv venv
    
    # Windows
    .\venv\Scripts\activate
    
    # Linux/Mac
    source venv/bin/activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run Migrations**:
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```

5.  **Run Server**:
    ```bash
    python manage.py runserver
    ```

The server will start at `http://127.0.0.1:8000/`.

## API Documentation

### Authentication
*   `POST /auth/register`: Register a new user.
    *   Body: `{ "email": "test@example.com", "password": "password123", "name": "Test User" }`
*   `POST /auth/login`: Login.
    *   Body: `{ "email": "test@example.com", "password": "password123" }`

### Transactions
*   `GET /transactions/`: List transactions (supports pagination & filtering).
    *   Query Params: `page`, `limit`, `type` (income/expense), `category`, `startDate`, `endDate`, `minAmount`, `maxAmount`.
*   `POST /transactions/`: Add transaction.
    *   Body: `{ "type": "expense", "category": "Food", "amount": 50, "description": "Lunch", "date": "2023-10-27T10:00:00Z" }`
    *   Note: `date` is optional, defaults to now.
*   `GET /transactions/stats`: Get financial summary (Total Income, Expense, Balance).
*   `GET /transactions/categories`: Get list of used categories.

### Budgets
*   `POST /budgets/`: Set monthly budget.
    *   Body: `{ "month": 10, "year": 2023, "amount": 1000 }`
*   `GET /budgets/summary`: Get budget vs actuals for a month.
    *   Query Params: `month`, `year`.

## Test Credentials
(Use these to test after registration or if you create a superuser)
*   **Email**: `admin@example.com`
*   **Password**: `admin123`
