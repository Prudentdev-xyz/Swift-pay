# SwiftPay

A full-stack digital banking web application built with HTML, CSS, Django, and Supabase PostgreSQL.

## Overview

SwiftPay is a demo banking app inspired by OPay. Users can register with their phone number, which automatically becomes their account number. Every new account receives a ₦10,000 welcome bonus. Users can send and receive money between SwiftPay accounts instantly.

## Features

- Register with phone number — no BVN or NIN required
- Phone number doubles as account number
- ₦10,000 welcome bonus on registration
- Send money to any SwiftPay account using phone number
- Receive money — share your phone number to get paid
- Full transaction history with credit and debit records
- JWT authentication — secure, token-based sessions
- Responsive design — works on desktop and mobile

## Tech Stack

| Layer            | Technology                            |
| ---------------- | ------------------------------------- |
| Frontend         | HTML, CSS, Vanilla JavaScript         |
| Backend          | Python, Django, Django REST Framework |
| Authentication   | JWT via djangorestframework-simplejwt |
| Database         | Supabase (PostgreSQL)                 |
| Password hashing | bcrypt                                |

## Project Structure

```
swift-pay/
├── frontend/
│   ├── index.html           # Landing page
│   ├── register.html        # Registration form
│   ├── login.html           # Login form
│   ├── dashboard.html       # User dashboard
│   ├── send.html            # Send money
│   ├── receive.html         # Receive money
│   └── transactions.html    # Transaction history
│
└── backend/
    ├── manage.py
    ├── requirements.txt
    ├── .env                  # Not committed — see setup
    ├── swiftpay/
    │   ├── settings.py
    │   ├── urls.py
    │   └── wsgi.py
    └── api/
        ├── views.py          # All business logic
        └── urls.py           # API routes
```

## API Endpoints

| Method | Endpoint                   | Description             | Auth Required |
| ------ | -------------------------- | ----------------------- | ------------- |
| POST   | /api/auth/register/        | Register new user       | No            |
| POST   | /api/auth/login/           | Login user              | No            |
| GET    | /api/transactions/account/ | Get account balance     | Yes           |
| POST   | /api/transactions/send/    | Send money              | Yes           |
| GET    | /api/transactions/history/ | Get transaction history | Yes           |
| POST   | /api/transactions/verify/  | Verify account exists   | No            |

## Database Tables

```sql
users        — id, full_name, phone_number, password, created_at
accounts     — id, user_id, phone_number, balance, created_at
transactions — id, sender_phone, receiver_phone, amount, type, description, status, created_at
```

## Setup and Installation

### Prerequisites

- Python 3.10+
- A Supabase account and project

### Backend Setup

```bash
# Clone the repository
git clone https://github.com/your-username/swift-pay.git
cd swift-pay/backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Create .env file
touch .env
```

Add the following to your `.env` file:

```env
SUPABASE_DB_HOST=db.your-project-ref.supabase.co
SUPABASE_DB_NAME=postgres
SUPABASE_DB_USER=postgres
SUPABASE_DB_PASSWORD=your_database_password
SUPABASE_DB_PORT=5432
JWT_SECRET=your_jwt_secret
```

### Run the Supabase SQL

Run this in your Supabase SQL editor to create the tables:

```sql
create table users (
  id uuid primary key default gen_random_uuid(),
  full_name text not null,
  phone_number text unique not null,
  password text not null,
  created_at timestamp default now()
);

create table accounts (
  id uuid primary key default gen_random_uuid(),
  user_id uuid references users(id),
  phone_number text unique not null,
  balance decimal(12,2) default 10000.00,
  created_at timestamp default now()
);

create table transactions (
  id uuid primary key default gen_random_uuid(),
  sender_phone text not null,
  receiver_phone text not null,
  amount decimal(12,2) not null,
  type text not null,
  description text,
  status text default 'SUCCESS',
  created_at timestamp default now()
);
```

### Start the Backend Server

```bash
cd backend
venv\Scripts\activate
python manage.py runserver
```

Server runs on `http://127.0.0.1:8000`

### Run the Frontend

Open any HTML file in the `frontend/` folder directly in your browser or use a live server extension in VS Code.

## How It Works

```
User registers with phone number
→ Account created automatically
→ ₦10,000 welcome bonus credited
→ JWT token issued and stored in localStorage

User sends money
→ Enter recipient phone number and amount
→ Backend verifies both accounts exist
→ Checks sender has sufficient balance
→ Deducts from sender, credits receiver
→ Two transaction records created (DEBIT for sender, CREDIT for receiver)
→ Both users see correct +/- in their history
```

## Color Palette

| Role         | Color                 |
| ------------ | --------------------- |
| Primary      | #059669 Emerald Green |
| Primary Dark | #047857 Deep Green    |
| Background   | #ffffff White         |
| Surface      | #f9fafb Off White     |
| Text         | #111827 Near Black    |
| Danger       | #ef4444 Red           |

## License

MIT License — free to use and modify.

```

```
