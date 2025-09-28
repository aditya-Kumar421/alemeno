# Credit Approval System

A Django REST API system for managing customer credit applications and loan approvals with automated credit scoring.

## Features

- **Customer Management**: Register and manage customer profiles
- **Credit Scoring**: Automated credit score calculation based on historical data
- **Loan Eligibility**: Check loan eligibility with dynamic interest rate adjustments
- **Loan Management**: Create, approve, and track loans
- **EMI Calculations**: Automated monthly installment calculations
- **Portfolio Tracking**: View customer loan portfolios and repayment status

## Tech Stack

- **Backend**: Django 5.2.6, Django REST Framework 3.16.1
- **Database**: PostgreSQL (with SQLite fallback for development)
- **Deployment**: Docker, Gunicorn
- **Python**: 3.11+

## API Endpoints

### Customer Management
- `POST /customers/register/` - Register a new customer

### Loan Operations
- `POST /loans/check-eligibility/` - Check loan eligibility
- `POST /loans/create-loan/` - Create a new loan
- `GET /loans/view-loan/{loan_id}/` - View specific loan details
- `GET /loans/view-loans/{customer_id}/` - View all loans for a customer

## Quick Start

### Prerequisites
- Python 3.11+
- PostgreSQL (optional - falls back to SQLite)
- Docker (optional)

### Local Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd credit_approval
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**
   
   Create a `.env` file in the project root:
   ```env
   # PostgreSQL Configuration (optional)
   POSTGRES_DB=your_db_name
   POSTGRES_USER=your_username
   POSTGRES_PASSWORD=your_password
   POSTGRES_HOST=localhost
   POSTGRES_PORT=5432
   ```
   
   If PostgreSQL variables are not provided, the system automatically falls back to SQLite.

5. **Database Setup**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Run Development Server**
   ```bash
   python manage.py runserver
   ```

   The API will be available at `http://localhost:8000/`

### Docker Setup

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

   The API will be available at `http://localhost:8000/`

## API Usage Examples

### Register a Customer
```bash
curl -X POST http://localhost:8000/customers/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "John",
    "last_name": "Doe",
    "age": 30,
    "monthly_income": 50000,
    "phone_number": 9876543210
  }'
```

### Check Loan Eligibility
```bash
curl -X POST http://localhost:8000/loans/check-eligibility/ \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 10.5,
    "tenure": 12
  }'
```

### Create a Loan
```bash
curl -X POST http://localhost:8000/loans/create-loan/ \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 1,
    "loan_amount": 100000,
    "interest_rate": 10.5,
    "tenure": 12
  }'
```

### View Loan Details
```bash
curl http://localhost:8000/loans/view-loan/1/
```

### View Customer Loans
```bash
curl http://localhost:8000/loans/view-loans/1/
```

## Credit Scoring Algorithm

The system calculates credit scores based on:

1. **Payment History (20 points)**: Percentage of past loans paid on time
2. **Loan Volume (20 points)**: Number of previous loans (inverse scoring)
3. **Current Year Activity (20 points)**: Loan activity in current year (inverse scoring)
4. **Approved Volume (20 points)**: Total approved loan volume
5. **Credit Utilization**: Current loans vs approved limit

### Interest Rate Slabs
- **Score > 50**: Approve at requested rate
- **Score 31-50**: Minimum 12% interest rate
- **Score 11-30**: Minimum 16% interest rate
- **Score ≤ 10**: Reject loan application

## Project Structure

```
credit_approval/
├── credit_approval/          # Main Django project
│   ├── settings.py          # Project settings
│   ├── urls.py              # Main URL configuration
│   └── wsgi.py              # WSGI configuration
├── users/                   # Customer management app
│   ├── models.py            # Customer model
│   ├── views.py             # Customer API views
│   ├── serializers.py       # Customer serializers
│   └── urls.py              # Customer URL patterns
├── loans/                   # Loan management app
│   ├── models.py            # Loan and EMI models
│   ├── views.py             # Loan API views
│   ├── serializers.py       # Loan serializers
│   ├── utils.py             # Credit scoring utilities
│   └── urls.py              # Loan URL patterns
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Docker Compose setup
└── README.md               # This file
```

## Development

### Running Tests
```bash
python manage.py test
```

### Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Django Admin
Create a superuser to access Django admin:
```bash
python manage.py createsuperuser
```

Access admin at: `http://localhost:8000/admin/`

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `POSTGRES_DB` | PostgreSQL database name | Falls back to SQLite |
| `POSTGRES_USER` | PostgreSQL username | Falls back to SQLite |
| `POSTGRES_PASSWORD` | PostgreSQL password | Falls back to SQLite |
| `POSTGRES_HOST` | PostgreSQL host | `localhost` |
| `POSTGRES_PORT` | PostgreSQL port | `5432` |

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support, please open an issue in the GitHub repository or contact the development team.
