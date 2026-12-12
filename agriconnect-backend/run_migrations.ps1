Write-Host "Starting AgriConnect PostgreSQL Container..."
docker-compose up -d postgres

Write-Host "Waiting 5 seconds for Postgres to be ready..."
Start-Sleep -Seconds 5

Write-Host "Generating initial Alembic migration..."
alembic revision --autogenerate -m "Initial schema"

Write-Host "Applying migrations to database..."
alembic upgrade head

Write-Host "Running seed script..."
python seed.py

Write-Host "Done!"
