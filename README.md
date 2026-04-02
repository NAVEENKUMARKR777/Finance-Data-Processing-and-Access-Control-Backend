# Finance Data Processing and Access Control Backend

A comprehensive backend system for managing financial records with role-based access control, built with FastAPI and SQLAlchemy.

## Features

- **User and Role Management**: Support for Viewer, Analyst, and Admin roles
- **Financial Records CRUD**: Create, read, update, and delete financial transactions
- **Role-Based Access Control**: Enforced permissions based on user roles
- **Dashboard Analytics**: Summary statistics, trends, and category breakdowns
- **Data Filtering**: Filter records by date, category, and transaction type
- **JWT Authentication**: Secure token-based authentication
- **Data Validation**: Comprehensive input validation and error handling

## User Roles

- **Viewer**: Can only view their own financial records and dashboard summaries
- **Analyst**: Can view their own records + admin records, create/update/delete their own records, access analytics
- **Admin**: Full access to all users, records, and system management

## Tech Stack

- **Backend**: FastAPI
- **Database**: SQLite (configurable to other databases)
- **ORM**: SQLAlchemy
- **Authentication**: JWT (JSON Web Tokens)
- **Validation**: Pydantic
- **Password Hashing**: bcrypt

## Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Initialize the database with sample data:
```bash
python init_db.py
```

## Running the Application

Start the development server:
```bash
python run.py
```

The API will be available at `http://localhost:8000`

## API Documentation

Once the server is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## Default Users

After running `init_db.py`, the following users are created:

- **Admin**: username=`admin`, password=`admin123`
- **Analyst 1**: username=`analyst1`, password=`analyst123`
- **Analyst 2**: username=`analyst2`, password=`analyst123`
- **Viewer**: username=`viewer1`, password=`viewer123`

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login and get access token

### Users
- `GET /api/users/me` - Get current user info
- `GET /api/users/` - List all users (Analyst+)
- `GET /api/users/{user_id}` - Get specific user (Analyst+)
- `POST /api/users/` - Create user (Admin only)
- `PUT /api/users/{user_id}` - Update user (Admin only)
- `DELETE /api/users/{user_id}` - Delete user (Admin only)

### Financial Records
- `GET /api/financial-records/` - List records with filtering
- `POST /api/financial-records/` - Create record (Analyst+)
- `GET /api/financial-records/{record_id}` - Get specific record
- `PUT /api/financial-records/{record_id}` - Update record (Analyst+, own records only for Analyst)
- `DELETE /api/financial-records/{record_id}` - Delete record (Analyst+, own records only for Analyst)

### Dashboard
- `GET /api/dashboard/summary` - Get dashboard summary
- `GET /api/dashboard/analytics` - Get detailed analytics (Analyst+)
- `GET /api/dashboard/categories` - Get category breakdown

## Usage Examples

### 1. Login and Get Token
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

### 2. Create a Financial Record
```bash
curl -X POST "http://localhost:8000/api/financial-records/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 1500.00,
    "transaction_type": "income",
    "category": "Salary",
    "description": "Monthly salary",
    "date": "2024-01-15T00:00:00"
  }'
```

### 3. Get Dashboard Summary
```bash
curl -X GET "http://localhost:8000/api/dashboard/summary" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### 4. Filter Financial Records
```bash
curl -X GET "http://localhost:8000/api/financial-records/?category=Food&transaction_type=expense&start_date=2024-01-01" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Project Structure

```
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── auth.py              # Authentication logic
│   └── routers/
│       ├── __init__.py
│       ├── auth.py          # Authentication endpoints
│       ├── users.py         # User management
│       ├── financial_records.py  # Financial record CRUD
│       └── dashboard.py     # Dashboard analytics
├── init_db.py               # Database initialization
├── run.py                   # Application runner
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Configuration

The application uses the following environment variables:

- `DATABASE_URL`: Database connection string (defaults to `sqlite:///./finance.db`)

## Security Features

- JWT-based authentication
- Password hashing with bcrypt
- Role-based access control
- Input validation and sanitization
- CORS middleware for cross-origin requests

## Database Schema

### Users Table
- `id`: Primary key
- `username`: Unique username
- `email`: Unique email
- `hashed_password`: Bcrypt hashed password
- `role`: User role (viewer/analyst/admin)
- `is_active`: Account status
- `created_at`: Account creation timestamp

### Financial Records Table
- `id`: Primary key
- `amount`: Transaction amount
- `transaction_type`: income/expense
- `category`: Transaction category
- `description`: Optional description
- `date`: Transaction date
- `owner_id`: Foreign key to users table
- `created_at`: Record creation timestamp
- `updated_at`: Last update timestamp

## Assumptions and Design Decisions

1. **Database Choice**: SQLite is used for simplicity but can be easily switched to PostgreSQL or MySQL
2. **Authentication**: JWT tokens with 30-minute expiration for security
3. **Role Hierarchy**: Admin > Analyst > Viewer with clear permission boundaries
4. **Data Access**: Users can only access their own data unless they have elevated permissions
5. **API Design**: RESTful endpoints with consistent response formats
6. **Error Handling**: Proper HTTP status codes and descriptive error messages
7. **Validation**: Comprehensive input validation using Pydantic models

## Future Enhancements

- Token refresh mechanism
- Rate limiting
- Pagination for large datasets
- Soft delete functionality
- Audit logging
- Email notifications
- Data export functionality
- Advanced search capabilities
- Multi-tenant support

## Testing

The codebase is structured to support easy testing. Test files should be placed in a `tests/` directory and can use the existing models and schemas for comprehensive API testing.

## License

This project is for educational and assessment purposes.
