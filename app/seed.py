# - - - - - Populating Database - - - - -

import requests #send HTTP requests to API

BASE_URL = "http://localhost:30001/products"

sample_products = [
    {
        "ProductID": "101",
        "ProductName": "Laptop",
        "ProductCategory": "Electronics",
        "Price": 1500.00,
        "Description": "High-end laptop."
    },
    {
        "ProductID": "102",
        "ProductName": "Chair",
        "ProductCategory": "Furniture",
        "Price": 299.99,
        "Description": "Office chair."
    }
]

def seed():
    for p in sample_products:
        requests.post(BASE_URL, json=p)

if __name__ == '__main__':
    seed()