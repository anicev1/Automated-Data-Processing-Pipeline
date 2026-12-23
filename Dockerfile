# start from an official Python image (same version as on my PC)
FROM python:3.11-slim

# working directory inside the container
WORKDIR /app

# install the dependencies first (Docker caches this step)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy the rest of the project into the container
COPY . .

# the API runs on port 8000
EXPOSE 8000

# start the API
CMD ["uvicorn", "Api.main:app", "--host", "0.0.0.0", "--port", "8000"]