# Package the FastAPI runtime and the existing demo bootstrap. The frontend
# copy preserves the backend's StaticFiles mount for direct API compatibility.
FROM python:3.12-slim
WORKDIR /opt/food4thought
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY app/ app/
COPY frontend/ frontend/
COPY data/restaurants.json data/restaurants.json
COPY data/drivers.json data/drivers.json
COPY docs/milestone3/docker_demo.py .
RUN mkdir -m 700 /demo-data && chown 10001:10001 /demo-data
USER 10001:10001
EXPOSE 8000
CMD ["python", "docker_demo.py"]
