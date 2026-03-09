# - - - - - Inventory Management App - - - - -
The objective of this project is to create a system that will keep track of products. It uses Flask API to handle requests, a MongoDB to store the main data & ElasticSearch to enable fast searching. Everything runs inside of kubernetes to keep the system running smoothly. 

# How can I deploy this application?
This project can be deployed via Minikube. To deploy via Minikube please follow this guide <https://minikube.sigs.k8s.io/docs/tutorials/kubernetes_101/module2/>

I deployed by using Docker desktop built in kubernetes cluster. In terminal run the following commands: 
- docker build -t inventory-app:latest .  #building image
#Deploy databases then the application:
- kubectl apply -f kubernetes/mongoDB-deployment.yaml 
- kubectl apply -f kubernetes/mongoDB-service.yaml
- kubectl apply -f kubernetes/elasticsearch-deployment.yaml
- kubectl apply -f kubernetes/elasticsearch-service.yaml 
- kubectl apply -f kubernetes/inventory-deployment.yaml
- kubectl apply -f kubernetes/inventory-service.yaml 
##when running on docker desktop may receive validation error, can bypass with --validate=false
#Check to see if pods are running: 
- kubectl get pods
#Access app: 
- http://localhost:30001
#Populate with seed data:
- python app/seed.py 
#Perform curl to test 
- curl http://localhost:30001/products 
- curl "http://localhost:30001/products/search?query=Laptop" #to test search query

# Curl Results 
<img width="1193" height="82" alt="Image" src="https://github.com/user-attachments/assets/ca90ab7c-3f83-4877-b4fb-bae5869fe301" /> 

<img width="1185" height="102" alt="Image" src="https://github.com/user-attachments/assets/338d6c08-d016-4b35-9a1e-e6eade2645cd" />

# How is this system set up? 
- Flask REST API: central application layer that handles routing. This is where the user send a request about a product. 

- MongoDB: primary data storage, stores the product records and handles the analytics 

-ElasticSearch: search index, maintains an index of product descriptions to provide easier searching 

**Both MongoDB & ElasticSearch get updated when a change is made **

# How do these scripts work?
- app.py -> central coordinator, it talks to the DB using environment variables, saves new products into MongoDB while also sending the description to ElasticSearch 

- seed.py -> traffic simulator, uploads a few test products to the system

- Dockerfile -> blueprint that packages code it can run inside of kubernetes, ensures the API launches on port 5000 when the pod starts 

# What is the purpose of the Kubernetes files? 
- mongoDB-deployment.yaml -> manages mongoDB container, uses mongo image and opens port 27017 so that it can listen for requests

- mongoDB-service.yaml -> provides a "nickname" (mongodb-service) for the DB so it can have a stable connection with the app 

- elasticsearch-deployment.yaml -> manages elasticsearch container, listens on port 9200 to accept requests from outside apps

- elasticsearch-service.yaml -> provides stable network address (elasticsearch-service) so the app can send queries to the correct place 

- inventory-deployment.yaml -> runs and connects the app by telling it where to find both MongoDB and ElasticSearch services

- inventory-service.yaml -> maps the computer's network to the app's internal port which allows us to see the inventory in our browser at port 30001




