# CampusFind – College Lost and Found Portal

CampusFind is a web-based Lost and Found Management System developed for Santhigiri College of Computer Sciences. It helps students and college staff report lost and found items, discover possible matches, submit claims, and manage item recovery through a centralized platform.

## Features

### Authentication
- User registration and login
- Email OTP verification
- Forgot password functionality
- Role-based access control

### Student Features
- Report lost items
- Report found items
- Upload item images
- Browse available items
- Search items by name, description and location
- View item details
- Receive matching notifications
- Submit claims for found items
- Track submitted claims

### Staff Features
- Staff dashboard
- View and manage reported items
- Access relevant item information

### College Admin Features
- Admin dashboard
- Manage student and staff accounts
- Activate and deactivate users
- Manage reported items
- Edit and delete items
- View and manage claims
- Approve or reject claims

### Smart Matching
- Automatically compare lost and found item details
- Calculate matching scores
- Generate matching notifications

### Claim Management
- Claim approval and rejection
- Update item status after approval
- Hide claimed item details from normal users after 24 hours
- Preserve item and claim records

## Technologies Used

| Component | Technology |
|---|---|
| Backend | Python, Django |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite |
| Authentication | Django Authentication |
| Email Verification | SMTP |
| Version Control | Git and GitHub |

## Project Structure

```text
CampusFind/
│
├── accounts/
├── claims/
├── dashboard/
├── items/
├── matching/
├── smartfind/
│
├── templates/
│   ├── accounts/
│   ├── claims/
│   ├── dashboard/
│   ├── items/
│   ├── matching/
│   ├── base.html
│   └── home.html
│
├── media/
├── manage.py
├── requirements.txt
├── db.sqlite3
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/ajaydevv05-droid/smartfind.git
```

### 2. Open the project folder

```bash
cd smartfind
```

### 3. Create a virtual environment

```bash
python -m venv env
```

### 4. Activate the virtual environment

Windows:

```bash
env\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Start the development server

```bash
python manage.py runserver
```

Open the application:

http://127.0.0.1:8000/

## User Roles

- Student
- Staff
- College Admin

## Future Enhancements

- Advanced AI-based item matching
- QR code-based item identification
- Mobile application integration
- Real-time notifications
- Analytics and reporting

## Developed For

Santhigiri College of Computer Sciences

## Repository

https://github.com/ajaydevv05-droid/smartfind

---

**CampusFind – Making Lost Items Found Again.**