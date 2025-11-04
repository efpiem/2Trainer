FROM python:3.11-slim

# Set the working directory
WORKDIR /app

# Install system dependencies, including cron
RUN apt-get update && apt-get install -y cron && apt-get clean

# Install Python dependencies
COPY requirements.txt /app
RUN pip install -r requirements.txt

# Copy the rest of the code
COPY . /app

# Start cron service and the Django application
CMD ["sh", "-c", "service cron start && python manage.py migrate && python manage.py runserver 0.0.0.0:8003"]
