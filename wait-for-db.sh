#!/bin/bash
# Wait for PostgreSQL to be ready and database to exist

set -e

host="$1"
user="$2"
password="$3"
database="$4"

shift 4
cmd="$@"

until PGPASSWORD="$password" psql -h "$host" -U "$user" -d "postgres" -c "SELECT 1" > /dev/null 2>&1; do
  >&2 echo "Postgres is unavailable - sleeping"
  sleep 1
done

>&2 echo "Postgres is up"

# Create database if it doesn't exist
PGPASSWORD="$password" psql -h "$host" -U "$user" -d "postgres" -tc "SELECT 1 FROM pg_database WHERE datname = '$database'" | grep -q 1 || \
PGPASSWORD="$password" psql -h "$host" -U "$user" -d "postgres" -c "CREATE DATABASE $database"

>&2 echo "Database $database is ready"

exec $cmd
