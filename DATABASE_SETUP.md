# Database Setup Instructions

## PostgreSQL Setup Commands

### 1. Install PostgreSQL (if not already installed)
```bash
# On Windows with Chocolatey
choco install postgresql

# Or download from: https://www.postgresql.org/download/windows/
```

### 2. Create Database
```sql
-- Connect to PostgreSQL as postgres user
CREATE DATABASE talentforge;
```

### 3. Create User (if needed)
```sql
-- Create user with password
CREATE USER postgres WITH PASSWORD 'root';

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE talentforge TO postgres;
```

### 4. Test Connection
```bash
# Test database connection
psql -h localhost -U postgres -d talentforge -W

# Or using connection string
psql "postgresql://postgres:root@localhost:5432/talentforge"
```

## Updated Configuration

### .env file changes:
```env
# Old (commented)
# DB_URL= postgresql://postgres.rjvbounravxtclomdnwr:root123457890!!!@aws-1-ap-southeast-2.pooler.supabase.com:5432/postgres

# New (local PostgreSQL)
DB_URL=postgresql://postgres:root@localhost:5432/talentforge
```

### Database.py changes:
- Removed SSL configuration (not needed for local PostgreSQL)
- Simplified connection string handling
- Removed Supabase-specific code

## Testing the Setup

### 1. Start PostgreSQL Service
```bash
# Windows Services
net start postgresql-x64-14

# Or restart if already running
net stop postgresql-x64-14
net start postgresql-x64-14
```

### 2. Test API Connection
```bash
# Start your FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Test database connectivity
curl http://localhost:8000/
```

### 3. Verify Tables Created
```sql
-- Connect to database and check tables
\c talentforge
\dt
```

## Troubleshooting

### Common Issues:
1. **PostgreSQL not running**: Start the PostgreSQL service
2. **Wrong password**: Check PostgreSQL user password
3. **Database doesn't exist**: Create the 'talentforge' database
4. **Port conflicts**: Ensure PostgreSQL is on port 5432

### Connection Issues:
```bash
# Check PostgreSQL status
pg_isready -h localhost -p 5432

# Check if port is in use
netstat -an | findstr 5432
```

## Next Steps

1. Ensure PostgreSQL is running
2. Verify database 'talentforge' exists
3. Test the API connection
4. Check that tables are created automatically on startup
