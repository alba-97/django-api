
# Django CRUD Auth

## Description

This project is a Django + Django REST Framework API that provides:

- JWT authentication using HttpOnly cookies (access + refresh)
- User registration with password validation
- Projects CRUD scoped to the authenticated user
- Nested tasks inside projects (create/update tasks through the project endpoints)
- Pagination and basic filtering

## Requirements

- Python 3.x

## Setup

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv venv

venv\Scripts\activate

python -m pip install -r requirements.txt
```

Run migrations:

```bash
python manage.py migrate
```

Start the server:

```bash
python manage.py runserver
```

The API will be available at:

`http://127.0.0.1:8000/`

## Authentication (Cookie-based JWT)

This API uses JWT tokens stored in HttpOnly cookies:

- Cookie `access`: short-lived access token
- Cookie `refresh`: refresh token

After logging in, protected endpoints can be accessed without sending the `Authorization` header, as long as the browser sends cookies.

### Register

`POST /api/auth/register/`

Body:

```json
{
  "username": "john",
  "email": "john@example.com",
  "password": "MyStrong#Pass1"
}
```

Password rules:

- Minimum length: 8
- Maximum length: 128
- At least one lowercase letter
- At least one uppercase letter
- At least one special character

### Login

`POST /api/auth/login/`

Body:

```json
{
  "username": "john",
  "password": "MyStrong#Pass1"
}
```

Response:

- Sets HttpOnly cookies `access` and `refresh`
- Returns the tokens in JSON as well

### Refresh

`POST /api/auth/refresh/`

- If cookies are present, no body is required.
- Alternatively, you can send:

```json
{
  "refresh": "<refresh_token>"
}
```

Returns a new access token and updates the `access` cookie.

### Logout

`POST /api/auth/logout/`

- Clears the `access` and `refresh` cookies
- If a refresh token is present, it will be blacklisted

## Projects

Base endpoint:

- `GET /api/projects/`
- `POST /api/projects/`
- `GET /api/projects/<id>/`
- `PUT /api/projects/<id>/`
- `PATCH /api/projects/<id>/`
- `DELETE /api/projects/<id>/`

All project endpoints require authentication and are scoped to the current user.

### Pagination

Projects list responses are returned as:

```json
{
  "data": [],
  "total": 0
}
```

Use:

- `GET /api/projects/?page=2`

### Filtering

- `searchTerm` filters by `title` and `description` using case-insensitive partial matching
- `technology` filters by `technology` using case-insensitive partial matching

Examples:

- `GET /api/projects/?searchTerm=auth`
- `GET /api/projects/?technology=django`
- `GET /api/projects/?searchTerm=auth&technology=django`

### Create project (with nested tasks)

`POST /api/projects/`

```json
{
  "title": "My Project",
  "description": "API example",
  "technology": "Django",
  "tasks": [
    { "title": "Task A", "is_done": false },
    { "title": "Task B", "is_done": true }
  ]
}
```

### Update project tasks

On `PUT`/`PATCH`, if you send `tasks`, the tasks list is synchronized:

- Items with an existing `id` are updated
- Items without `id` are created
- Existing tasks not included in the payload are deleted

Example:

`PUT /api/projects/<id>/`

```json
{
  "title": "My Project (updated)",
  "description": "API example",
  "technology": "Django",
  "tasks": [
    { "id": 1, "title": "Task A (updated)", "is_done": true },
    { "title": "New Task", "is_done": false }
  ]
}
```
