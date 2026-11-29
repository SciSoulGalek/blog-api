# Blog API

A Django REST Framework project providing a RESTful blogging API with JWT authentication, post and comment management, Redis caching, and asynchronous email notifications using Celery.

## Technologies

- Python 3.11
- Django 5.2
- Django REST Framework
- PostgreSQL
- Simple JWT
- Redis
- Celery
- Django Unfold
- Faker

## Features

- Custom user model and user registration.
- JWT authentication with access and refresh tokens.
- User profile retrieval and updates.
- Blog categories, tags, posts, and comments.
- Post creation, editing, and deletion with permission checks.
- Pagination and category-based post filtering.
- Redis caching for category and tag lists.
- Celery background task for email notifications when a user comments on a post.
- Django Unfold administration panel.
- Database seeding and custom ORM queries.

## Project Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd blog-api
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv env
.\env\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements/base.txt
pip install -r requirements/dev.txt
```

### 4. Configure environment variables

Create the local environment file:

```powershell
Copy-Item settings/.env.example settings/.env
```

Configure the variables in `settings/.env`:

```env
BLOG_ENV_ID=local
BLOG_SECRET_KEY=replace-with-a-secret-key
BLOG_DEBUG=True
BLOG_REDIS_URL=redis://localhost:6379/0

BLOG_DB_NAME=blog
BLOG_DB_USER=postgres
BLOG_DB_PASSWORD=your-database-password
BLOG_DB_HOST=localhost
BLOG_DB_PORT=5432
```

Update the database credentials and secret key according to your local environment.

Do not commit your actual `.env` file.

### 5. Set up PostgreSQL

Create a PostgreSQL database matching `BLOG_DB_NAME` and ensure the configured database user has access to it.

### 6. Start Redis

Redis is used for caching and as the Celery message broker.

Using Docker:

```bash
docker run -d --name blog-redis -p 6379:6379 redis
```

To verify that Redis is running:

```bash
docker exec blog-redis redis-cli ping
```

Expected response:

```text
PONG
```

### 7. Apply migrations

```bash
python manage.py migrate
```

### 8. Create an administrator

```bash
python manage.py createsuperuser
```

### 9. Run the development server

```bash
python manage.py runserver
```

The API will be available at:

```text
http://127.0.0.1:8000/
```

The administration panel is available at:

```text
http://127.0.0.1:8000/admin/
```

## Running Celery

Celery processes email notifications asynchronously using Redis as its broker.

Start a Celery worker in a separate terminal:

```bash
celery -A settings.celery:app worker --loglevel=info --pool=solo
```

The `solo` pool is used for compatibility with Windows.

When a user submits a comment, the API sends a task to Celery. The worker retrieves the comment, identifies the post author, and sends an email notification.

## API Documentation

All API endpoints use the following base URLs:

- Authentication: `/api/auths/v1/`
- Blog: `/api/blog/v1/`

All endpoints use HTTP methods and JSON request bodies where applicable. Paths do not require trailing slashes.

### Authentication Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| POST | `/api/auths/v1/users/register` | Register a new user | Public |
| POST | `/api/auths/v1/users/login` | Authenticate a user | Public |
| GET | `/api/auths/v1/users/me` | Retrieve the current user's profile | JWT |
| PATCH | `/api/auths/v1/users/me` | Update the current user's profile | JWT |
| POST | `/api/auths/v1/token/refresh` | Refresh the access token | Refresh token |

#### Registration

Example request:

```json
{
  "email": "user@example.com",
  "first_name": "John",
  "last_name": "Smith",
  "password": "StrongPassword123!"
}
```

#### Login

Example request:

```json
{
  "email": "user@example.com",
  "password": "StrongPassword123!"
}
```

Successful login returns user information in the response body and JWT tokens in response headers:

- `X-Access-Token`
- `X-Refresh-Token`

Use the access token in authenticated requests:

```text
Authorization: Bearer <access_token>
```

#### Refresh Token

Send the refresh token in the request body:

```json
{
  "refresh": "<refresh_token>"
}
```

The new access token is returned in the `X-Access-Token` response header.

Access tokens expire after 15 minutes. Refresh tokens expire after 1 day.

### Blog Metadata Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/api/blog/v1/categories` | Retrieve all categories | Public |
| GET | `/api/blog/v1/tags` | Retrieve all tags | Public |

Both endpoints use Redis caching with a 10-minute expiration time.

### Post Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/api/blog/v1/posts` | Retrieve published posts | Public |
| POST | `/api/blog/v1/posts` | Create a post | JWT |
| GET | `/api/blog/v1/posts/{id}` | Retrieve a post | Public / author |
| PATCH | `/api/blog/v1/posts/{id}` | Update a post | Author |
| DELETE | `/api/blog/v1/posts/{id}` | Delete a post | Author / staff |

Post creation example:

```json
{
  "title": "My First Post",
  "body": "This is the content of my first post.",
  "category": 1,
  "tags": [1, 2],
  "status": "published"
}
```

Post listing supports pagination and category filtering.

Example:

```text
GET /api/blog/v1/posts?page=2
GET /api/blog/v1/posts?category=technology
```

Posts are ordered from newest to oldest.

### Comment Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/api/blog/v1/posts/{id}/comments` | Retrieve comments for a post | Public |
| POST | `/api/blog/v1/posts/{id}/comments` | Add a comment | JWT |

Comment creation example:

```json
{
  "body": "Great post!"
}
```

When a comment is successfully created, a Celery task is queued to notify the post author by email. Comments written by the post author themselves do not trigger a notification.

## Permissions

- Anyone can register, log in, browse published posts, and retrieve categories and tags.
- Authenticated users can manage their own profiles and create posts.
- Only post authors can update their posts.
- Post authors and staff users can delete posts.
- Authors can retrieve their own draft posts.
- Authenticated users can comment on published posts.
- Only the post author receives notifications about comments on their posts.

## Database Seeding

The project includes a management command for generating sample data.

Generate default sample data:

```bash
python manage.py seed
```

Default counts:

- 20 users
- 100 posts
- 500 comments

Generate custom amounts:

```bash
python manage.py seed --users 5 --posts 20 --comments 50
```

Clear generated data and reseed:

```bash
python manage.py seed --clear
```

Existing superuser accounts are preserved.

## Django ORM Queries

The project includes 50 ORM queries covering:

- Filtering, searching, sorting, and pagination.
- Model relationships and Q/F expressions.
- Aggregations and annotations.
- Subqueries, OuterRef, and Exists.
- Conditional expressions and database modifications.

Run all default queries:

```bash
python manage.py queries
```

Run a specific query:

```bash
python manage.py queries --number 6
```

Display generated SQL:

```bash
python manage.py queries --number 6 --sql
```

Queries 40–44 modify database records and must be executed individually.

## Administration Panel

The project uses Django Unfold to provide an enhanced administration interface.

Features include:

- Dashboard with user, post, draft, and comment statistics.
- Posts per category chart.
- Top authors table.
- Post and comment management.
- Category and tag management.
- Published and draft post filters.
- User and group management.

## Screenshots

Administration panel screenshots are available in `docs/screenshots/`.

| Screenshot | File |
|---|---|
| Dashboard | `dashboard.png` |
| Post list | `post-list.png` |
| Post edit page | `post-edit.png` |
| User list | `user-list.png` |

## Entity-Relationship Diagram

![Blog API ERD](docs/erd.svg)

## API Testing

The API can be tested using Postman.

The collection covers:

- User registration, login, profile management, and token refresh.
- Category and tag retrieval.
- Post creation, retrieval, updating, deletion, and listing.
- Comment retrieval and creation.

For authenticated requests, configure the `Authorization` header with a valid access token.

