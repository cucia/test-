#!/bin/bash
# Auto Sentry Django Application Entrypoint Script
set -e

echo "🚀 Starting Auto Sentry Application..."

# Function to wait for a service to be ready
wait_for_service() {
    local host=$1
    local port=$2
    local service_name=$3
    local retries=30
    
    echo "⏳ Waiting for $service_name to be ready..."
    until nc -z $host $port || [ $retries -eq 0 ]; do
        echo "   $service_name is not ready yet, waiting..."
        sleep 2
        retries=$((retries - 1))
    done
    
    if [ $retries -eq 0 ]; then
        echo "❌ Timeout waiting for $service_name"
        exit 1
    fi
    
    echo "✅ $service_name is ready!"
}

# Wait for MySQL
wait_for_service mysql 3306 "MySQL Database"

# Wait for ZAP  
wait_for_service zap 8080 "OWASP ZAP"

# Wait for Redis
wait_for_service redis 6379 "Redis Cache"

echo "📦 All services are ready!"

# Navigate to the Django project directory
cd /app/autosentry

echo "🔄 Running database migrations..."
python manage.py makemigrations usermanagement
python manage.py makemigrations domain_clone_detection  
python manage.py makemigrations
python manage.py migrate

echo "👤 Creating superuser if not exists..."
python manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@autosentry.com', 'admin123')
    print("✅ Superuser 'admin' created")
else:
    print("✅ Superuser 'admin' already exists")
EOF

echo "📊 Collecting static files..."
python manage.py collectstatic --noinput

echo "🌐 Starting Django development server..."
python manage.py runserver 0.0.0.0:8000
