#Dockerfile is the blueprint to packaging app into a container 
#It will use a python 3.9-slim version to keep image size small and support faster deployments
#it will work in /app to install requirements & copy app code into container
#exposes port 5000 which is the port the app will use 

FROM python:3.9-slim
WORKDIR /app
COPY app/requirements.txt .
RUN pip install -r requirements.txt
COPY app/ .
EXPOSE 5000
CMD ["python", "app.py"]