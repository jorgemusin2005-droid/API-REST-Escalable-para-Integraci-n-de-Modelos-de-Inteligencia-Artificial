# API Guide

Base URL local:

```text
http://localhost:8000/api/v1
```

Swagger UI:

```text
http://localhost:8000/docs
```

## 1. Register A User

```http
POST /api/v1/users/
Content-Type: application/json
```

```json
{
  "email": "demo@example.com",
  "full_name": "Demo User",
  "password": "Password123"
}
```

## 2. Login

```http
POST /api/v1/auth/login/access-token
Content-Type: application/x-www-form-urlencoded
```

Body:

```text
username=demo@example.com
password=Password123
```

Response:

```json
{
  "access_token": "jwt-token",
  "token_type": "bearer"
}
```

Use this token as:

```http
Authorization: Bearer jwt-token
```

## 3. Create A Project

```http
POST /api/v1/projects/
Authorization: Bearer jwt-token
Content-Type: application/json
```

```json
{
  "name": "Customer Feedback Analysis",
  "description": "Demo project for AI text analysis"
}
```

## 4. Create A Document

```http
POST /api/v1/projects/{project_id}/documents
Authorization: Bearer jwt-token
Content-Type: application/json
```

```json
{
  "title": "Feedback sample",
  "content": "The product is useful and support answered quickly.",
  "language": "en",
  "source": "manual",
  "metadata": {
    "channel": "support"
  }
}
```

## 5. Run AI Analysis

```http
POST /api/v1/documents/{document_id}/analysis
Authorization: Bearer jwt-token
```

The mock analyzer returns sentiment, confidence, summary and categories. Results are persisted in relational tables.

## 6. Query Analytics

```http
GET /api/v1/projects/{project_id}/analytics/sentiment-distribution
Authorization: Bearer jwt-token
```

```http
GET /api/v1/projects/{project_id}/analytics/categories
Authorization: Bearer jwt-token
```

## 7. Metrics

```http
GET /api/v1/metrics
```

Returns completed/failed analysis job counts and average processing time.
