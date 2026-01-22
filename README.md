# CallMeRemainder

A FastAPI application for managing reminders with automatic phone call notifications via Vapi.

## Features

- Create, read, update, and delete reminders
- Automatic phone calls via Vapi when reminder time is reached
- Phone number validation (E.164 format)
- Timezone support with automatic UTC conversion
- Background worker for processing due reminders
- Filtering, searching, and sorting of reminders
- Status tracking (PENDING, COMPLETED, FAILED)

## Setup

### 1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 2. Install dependencies:
```bash
pip install -e .
```

### 3. Set up environment variables:

Create a `.env` file in the project root with the following variables:

```bash
# Application Settings
APP_NAME=CallMeRemainder
DEBUG=False

# Database Configuration
DATABASE_URL=sqlite:///./reminders.db

# Vapi Configuration (Required)
VAPI_API_KEY=your_vapi_api_key_here
VAPI_PHONE_NUMBER_ID=your_phone_number_id  # Optional, if required by Vapi
VAPI_ASSISTANT_ID=your_assistant_id  # Optional, but recommended. Create an assistant in Vapi dashboard

# Worker Configuration (Optional)
WORKER_CHECK_INTERVAL_SECONDS=30  # How often to check for due reminders
VAPI_RETRY_ATTEMPTS=3  # Number of retry attempts for failed calls
```

**Getting Vapi API Key:**
1. Sign up at [Vapi.ai](https://vapi.ai)
2. Get your API key from the dashboard
3. Create an assistant in the Vapi dashboard (recommended) and get the assistant ID
4. Optionally configure a phone number ID if required

**Important:** Vapi requires either an `assistantId` or a `serverUrl` webhook to make calls. The application uses the `vapi-python` library. If you don't have an assistant ID, you'll need to set up a webhook server URL that handles the call flow and speaks the message.

**Note:** If `DATABASE_URL` is not set or is empty, the application will default to `sqlite:///./reminders.db` in the project root.

### 4. Initialize the database:
```bash
python3 scripts/init_db.py
```

This will:
- Create the `reminders.db` file
- Create all database tables
- Display the table schema

### 5. Run the application:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## API Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### Reminders

- `POST /api/reminders` - Create a new reminder
- `GET /api/reminders` - List reminders (with filtering, searching, sorting)
- `GET /api/reminders/{id}` - Get a single reminder
- `PUT /api/reminders/{id}` - Update a reminder
- `DELETE /api/reminders/{id}` - Delete a reminder

### Query Parameters for List Endpoint

- `status` - Filter by status (PENDING, COMPLETED, FAILED)
- `search` - Search in title and message (case-insensitive)
- `skip` - Number of records to skip (pagination)
- `limit` - Maximum number of records to return (default: 100, max: 1000)
- `sort_by` - Field to sort by (scheduled_time, created_at, title)
- `sort_order` - Sort order (asc, desc)

### Example Request

```bash
# Create a reminder
curl -X POST "http://localhost:8000/api/reminders" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Team Meeting",
    "message": "Don't forget about the team meeting at 3 PM",
    "phone_number": "+14155552671",
    "scheduled_time": "2024-12-20T15:00:00",
    "timezone": "America/New_York"
  }'

# List reminders
curl "http://localhost:8000/api/reminders?status=PENDING&limit=10"
```

## How Scheduling Works

The application uses a **background worker** that runs periodically (every 30 seconds by default) to check for due reminders:

1. The worker queries the database for reminders where:
   - `scheduled_time <= current_time` (UTC)
   - `status = PENDING`

2. For each due reminder:
   - Makes a phone call using Vapi API
   - Updates reminder status:
     - `COMPLETED` if call succeeds
     - `FAILED` if call fails after retries

3. The worker continues processing even if one reminder fails, ensuring other reminders are not blocked.

**Key Design Decisions:**
- All `scheduled_time` values are stored in UTC
- User-provided local time + timezone is converted to UTC on create/update
- Periodic checking (every 30s) is simpler and more reliable than per-reminder scheduling
- Retry logic with exponential backoff for Vapi API calls

## Testing the Call Workflow

To quickly test the reminder and call functionality:

1. **Create a reminder 2-3 minutes in the future:**
```bash
# Get current time + 2 minutes in your timezone
# Example for EST (UTC-5):
curl -X POST "http://localhost:8000/api/reminders" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test Reminder",
    "message": "This is a test reminder call",
    "phone_number": "+14155552671",
    "scheduled_time": "2024-12-20T14:02:00",
    "timezone": "America/New_York"
  }'
```

2. **Check the reminder status:**
```bash
curl "http://localhost:8000/api/reminders"
```

3. **Wait for the scheduled time** - The background worker will:
   - Detect the due reminder
   - Make a Vapi call to the phone number
   - Speak the reminder message
   - Update status to COMPLETED or FAILED

4. **Verify the status changed:**
```bash
curl "http://localhost:8000/api/reminders/{reminder_id}"
```

## Database

The application uses SQLite by default. The database file (`reminders.db`) will be created in the project root directory.

### View Database Schema

To view the database schema without creating tables:
```bash
python3 scripts/view_schema.py
```

### Database Model

The `Reminder` model includes:
- `id`: Integer (primary key)
- `title`: String (required, 1-200 characters)
- `message`: String (required, what will be spoken)
- `phone_number`: String (required, E.164 format, e.g., +14155552671)
- `scheduled_time`: DateTime (required, stored in UTC)
- `timezone`: String (required, e.g., "America/New_York")
- `status`: Enum (PENDING, COMPLETED, FAILED)
- `created_at`: DateTime (auto-managed)
- `updated_at`: DateTime (auto-managed)

## Validation

- **Phone Number**: Must be in E.164 format (e.g., +14155552671)
- **Scheduled Time**: Must be in the future
- **Timezone**: Must be a valid timezone string (e.g., "America/New_York", "UTC")
- **Title**: 1-200 characters
- **Message**: Required, minimum 1 character

## Error Handling

- Failed Vapi calls are retried up to 3 times (configurable) with exponential backoff
- Reminders that fail after all retries are marked as `FAILED`
- Worker continues processing even if individual reminders fail
- All errors are logged for debugging

## Troubleshooting

### Calls Not Being Made

1. **Check Vapi API Key**: Ensure `VAPI_API_KEY` is set correctly in `.env`
2. **Check Worker Logs**: Look for errors in the application logs
3. **Verify Reminder Status**: Check if reminder status is `PENDING`
4. **Check Scheduled Time**: Ensure `scheduled_time` is in UTC and in the past
5. **Check Worker Interval**: Verify `WORKER_CHECK_INTERVAL_SECONDS` is reasonable (default: 30s)

### Phone Number Validation Errors

- Ensure phone number is in E.164 format: `+[country code][number]`
- Example: `+14155552671` (US number)
- Example: `+442071234567` (UK number)

### Timezone Issues

- All times are stored in UTC internally
- User-provided local time is converted to UTC using the timezone
- Use standard timezone names (e.g., "America/New_York", not "EST")

## Architecture

```
app/
├── main.py          # FastAPI app, startup/shutdown events
├── routers.py       # API endpoints
├── models.py        # SQLAlchemy models
├── schemas.py       # Pydantic schemas with validation
├── crud.py          # Database operations
├── vapi.py          # Vapi API integration
├── worker.py        # Background worker for processing reminders
├── scheduler.py      # APScheduler setup
├── database.py      # Database engine and session
├── config.py        # Application settings
└── utils.py         # Utility functions (phone validation, timezone conversion)
```

## License

MIT
