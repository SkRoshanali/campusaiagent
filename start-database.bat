@echo off
echo Starting PostgreSQL Database...
docker run --name codepath_db -e POSTGRES_USER=codepath_user -e POSTGRES_PASSWORD=codepath_password -e POSTGRES_DB=codepath_db -p 5432:5432 -d postgres:17-alpine
echo Database started on port 5432
echo.
echo Database Connection Details:
echo Host: localhost
echo Port: 5432
echo Database: codepath_db
echo Username: codepath_user
echo Password: codepath_password
pause