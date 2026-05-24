### Booking System

This is Booking System

### Installation

You can install this app using the [bench](https://github.com/frappe/bench) CLI:

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app $URL_OF_THIS_REPO --branch develop
bench install-app booking_system
```

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/booking_system
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### CI

This app can use GitHub Actions for CI. The following workflows are configured:

- CI: Installs this app and runs unit tests on every push to `develop` branch.
- Linters: Runs [Frappe Semgrep Rules](https://github.com/frappe/semgrep-rules) and [pip-audit](https://pypi.org/project/pip-audit/) on every pull request.


### License

mit

# Booking System — Frappe Custom App

A mini healthcare booking system built on Frappe Framework v15.

## Features
- Service Provider management (Doctor / Nurse / Therapist)
- Service Booking with auto-assign based on distance & rating
- Price calculation based on distance
- Email notification on booking creation
- Booking Approval Workflow
- Admin Dashboard with date filters
- Provider Performance Report

## DocTypes
- Service Category
- Service Provider
- Service Booking

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/method/booking_system.api.create_booking` | Create a new booking |
| POST | `/api/method/booking_system.api.get_available_providers` | Get providers by location |
| POST | `/api/method/booking_system.api.accept_booking` | Provider accepts booking |
| GET  | `/api/method/booking_system.api.booking_status` | Get booking details |

## Installation

### Prerequisites
- Frappe Bench v15
- Python 3.10+
- MariaDB 10.6+

### Steps

```bash
# 1. Get the app
bench get-app booking_system https://github.com/YOUR_USERNAME/booking_system

# 2. Install on your site
bench --site your-site.local install-app booking_system

# 3. Run migrations
bench --site your-site.local migrate

# 4. Build assets
bench build --app booking_system

# 5. Restart
bench restart
```

## API Usage

### Create Booking
```bash
curl -X POST http://localhost:8000/api/method/booking_system.api.create_booking \
  -H "Content-Type: application/json" \
  -d '{
    "customer_name": "John Doe",
    "customer_email": "john@example.com",
    "customer_phone": "9876543210",
    "customer_lat": 23.0225,
    "customer_lng": 72.5714,
    "service_category": "General Consultation",
    "booking_date": "2026-05-25",
    "booking_time": "10:00:00"
  }'
```

### Get Available Providers
```bash
curl -X POST http://localhost:8000/api/method/booking_system.api.get_available_providers \
  -H "Content-Type: application/json" \
  -d '{"latitude": 23.0225, "longitude": 72.5714, "radius_km": 50}'
```

### Accept Booking
```bash
curl -X POST http://localhost:8000/api/method/booking_system.api.accept_booking \
  -H "Content-Type: application/json" \
  -d '{"booking_id": "BOOK-0001", "provider_id": "PROV-0001"}'
```

### Booking Status
```bash
curl "http://localhost:8000/api/method/booking_system.api.booking_status?booking_id=BOOK-0001"
```

## Admin Features
- **Dashboard**: `/app/booking-dashboard`
- **Report**: Search → Provider Performance
- **Workflow**: Booking Approval (Pending → Accepted → Completed)

## License
MIT
