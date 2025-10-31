# Async Image API (aiohttp + asyncpg)

## Requirements
- Python 3.9+ (the project is configured with this in `pyproject.toml`)
- PostgreSQL 14.1+

## Setup with uv
1. Create and fill `.env` with environment variables (examples):
```
# Database
DB_HOST=127.0.0.1
DB_PORT=5432
DB_NAME=images
DB_USER=postgres
DB_PASSWORD=postgres

# API
API_TOKEN=testtoken
HOST=0.0.0.0
PORT=8080

# Logging
LOG_DIR=logs
LOG_LEVEL=INFO
```

2. Install dependencies using uv:
```
uv sync
```

3. Initialize database schema (PostgreSQL):
```
psql -h %DB_HOST% -p %DB_PORT% -U %DB_USER% -d %DB_NAME% -f sql/init.sql
```
On Linux/macOS:
```
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" -f sql/init.sql
```

4. Run the app:
```
uv run -m src.main
```

## Endpoints
- POST `/upload` (Bearer auth): multipart/form-data with required field `file` and optional form fields `quality`, `x`, `y`
- GET `/images/{id}` (Bearer auth): returns JPEG image by UUID
- GET `/logs` (Bearer auth): returns recent application logs

### Authorization
All endpoints require Bearer token. Send header:
```
Authorization: Bearer <API_TOKEN>
```

### POST /upload: parameters and examples
The handler expects a multipart form. Parameters:
- `file` (required): image file (jpeg, png, bmp, gif, tiff, webp)
- `quality` (optional, int 1–95): JPEG quality
- `x` (optional, int): target width in pixels
- `y` (optional, int): target height in pixels

If `x` and/or `y` provided, image is resized to that exact size.
If `quality` provided, JPEG is saved with given quality; otherwise defaults to 85 with optimization.

Curl example:
```
curl -X POST "http://localhost:8080/upload" ^
  -H "Authorization: Bearer %API_TOKEN%" ^
  -F "file=@path/to/image.png" ^
  -F "quality=80" ^
  -F "x=1024" ^
  -F "y=768"
```

Curl example (bash):
```
curl -X POST "http://localhost:8080/upload" \
  -H "Authorization: Bearer $API_TOKEN" \
  -F "file=@path/to/image.png" \
  -F "quality=80" \
  -F "x=1024" \
  -F "y=768"
```

Response:
```
{
  "id": "<uuid>",
  "width": 1024,
  "height": 768,
  "content_type": "image/jpeg",
  "size_bytes": 12345
}
```

### GET /images/{id}
Returns the stored JPEG image bytes.

### GET /logs
Returns the last up-to-1MB of the `logs/app.log` file.

## Notes
- Non-JPEG inputs are converted to JPEG; JPEGs may be recompressed/resized based on the optional parameters.
- Logs stored in `logs/app.log` with format: `%(asctime)s,%(msecs)d: %(route)s: %(functionName)s: %(levelname)s: %(message)s`.
