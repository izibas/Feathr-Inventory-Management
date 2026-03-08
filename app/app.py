#Importing necessary libraries (Flask, PyMongo,ElasticSearch )
from flask import Flask, request, jsonify
from pymongo import MongoClient
from elasticsearch import Elasticsearch
import os

#Creating web app
app = Flask(__name__)

#Using env. vars. to find the addresses of the DBs
MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongodb-service:27017/")
ES_HOST = os.getenv("ES_HOST", "http://elasticsearch-service:9200")

#Establishing connections to DBs
db = MongoClient(MONGO_URI).inventory_db
es = Elasticsearch([ES_HOST])

# - - - - - CRUD Operations on MongoDB & looping in ElasticSearch - - - - -

#Lines 20-27 POST /products - Adds a new product then new product info. saved in MongoDB & ElasticSearch
@app.route('/products', methods=['POST'])
def add_product():
    data = request.json
    # Save full data to Mongo
    db.products.insert_one(data.copy())
    # Save description to ES for search
    es.index(index="products", id=data['ProductID'], body={"Description": data.get('Description', "")})
    return jsonify({"message": "Added"}), 201

#Lines 29-33 GET /products - allows users to list all items in DB
@app.route('/products', methods=['GET'])
def list_products():
    # Returns everything in JSON format but ID number
    products = list(db.products.find({}, {"_id": 0}))
    return jsonify(products)

#Lines 36-39 GET /products/{id} - parses through all products to find matching ID
@app.route('/products/<id>', methods=['GET'])
def get_product(id):
    # if product is found will show it, if not "Error: Not found" message
    product = db.products.find_one({"ProductID": id}, {"_id": 0})
    return jsonify(product) if product else (jsonify({"err": "Not found"}), 404)

#Lines 43-49 PUT /products/{id} - Updating an existing product with new info.
@app.route('/products/<id>', methods=['PUT'])
def update_product(id):
    data = request.json
    #Line 49 finds item with correct ID and updates it with the new info.
    db.products.update_one({"ProductID": id}, {"$set": data})
    #Line 51 once description is changed, elasticsearch will also update to ensure consistent results
    if 'Description' in data:
        es.update(index="products", id=id, body={"doc": {"Description": data['Description']}})
    #Confirms that updates were made in both MongoDB & ElasticSearch   
    return jsonify({"message": "Updated"})

#Lines 56-60, DELETE /products/{id} - "the trash bin" deletes item 
@app.route('/products/<id>', methods=['DELETE'])
def delete_product(id):
    #delete item from MongoDB
    db.products.delete_one({"ProductID": id})
    #delete item from ElasticSearch
    es.delete(index="products", id=id, ignore=[404])
    #yay its gone!
    return jsonify({"message": "Deleted"})

# - - - - - Search & Analytics (ElasticSearch) - - - - -
#creating search endpoint to retrieve data
@app.route('/products/search', methods=['GET'])
def search():
    #searching products to find description matching query
    res = es.search(index="products", q=f"Description:{request.args.get('query')}")
    return jsonify(res)

#creating analytics endpoint to aggregate data from MongoDB & ElasticSearch
@app.route('/products/analytics', methods=['GET'])
def get_analytics():
    #grouping products by ProductCategory using mongodb aggregation pipeline to give avg $$
    m_data = list(db.products.aggregate([{"$group": {"_id": "$ProductCategory", "count": {"$sum": 1}, "avgP": {"$avg": "$Price"}}}]))
    es_total = es.count(index="products")['count']
    #simple json to output average price of each category
    return jsonify({
        "total": sum(i['count'] for i in m_data),
        "es_count": es_total,
        "categories": len(m_data),
        "avg_price": [i['avgP'] for i in m_data]
    })
#launching server on port 5000 & host 0.0.0.0 to access from outside local container
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)