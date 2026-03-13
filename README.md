1. Project Overview

This project is a RESTful API for managing products, inventory, dealers, and orders.
It simulates a basic inventory and order processing system where dealers place orders for products, inventory stock is managed, and order status transitions are enforced through defined business rules.

The system ensures proper stock validation, stock deduction, order lifecycle management, and inventory adjustments.

Features Implemented
Product Management

Create, view, update, and delete products

Each product has a unique SKU

Product information includes name, description, and price

Dealer Management

Manage dealer details

Dealers can place multiple orders

Inventory Management

Each product has associated inventory

Manual stock adjustments allowed (admin use)

Inventory tracks stock quantity and last updated details

Order Management

Orders created by dealers

Each order contains multiple order items

Orders follow a strict lifecycle:

Draft → Confirmed → Delivered
Order Item Management

Each item represents a product in an order

line_total = quantity × unit_price

total_amount automatically calculated for orders

Business Rules Implemented
Stock Validation

Order confirmation checks if requested quantity is available

Entire order rejected if any product has insufficient stock

Stock Deduction

Stock is deducted only when order is confirmed

Order Status Rules

Draft → Confirmed → Delivered

Invalid transitions are rejected

Order Editing Restrictions

Draft orders can be edited

Confirmed/Delivered orders cannot be modified

Stock Restoration (Bonus)

Deleting a confirmed order restores stock quantities

Automatic Calculations

line_total = quantity × unit_price

total_amount = sum of all line_totals

order_number auto-generated in format:

ORD-YYYYMMDD-XXXX
2. Tech Stack

Backend Framework

Python

Django

Django REST Framework

Database

SQLite (default for development)

Other Tools

Postman / Thunder Client for API testing

Git for version control

3. Setup Instructions
1. Clone the repository
git clone https://github.com/your-username/your-repo.git
cd your-repo
2. Create Virtual Environment
python -m venv venv

Activate environment

Mac/Linux:

source venv/bin/activate

Windows:

venv\Scripts\activate
3. Install Dependencies
pip install -r requirements.txt
4. Apply Migrations
python manage.py makemigrations
python manage.py migrate
5. Create Superuser (optional)
python manage.py createsuperuser
6. Run Development Server
python manage.py runserver

Server will run at:

http://127.0.0.1:8000/
4. API Documentation

Base URL

http://127.0.0.1:8000/api/
Products API
List Products
GET /api/products/

Response Example

[
 {
  "id": 1,
  "sku": "P001",
  "name": "Laptop",
  "price": "50000.00"
 }
]
Create Product
POST /api/products/

Request

{
 "sku": "P002",
 "name": "Mouse",
 "description": "Wireless mouse",
 "price": 500
}
Get Product
GET /api/products/{id}/
Update Product
PUT /api/products/{id}/
Delete Product
DELETE /api/products/{id}/
Dealers API
List Dealers
GET /api/dealers/
Create Dealer
POST /api/dealers/

Example

{
 "dealer_code": "DL001",
 "name": "ABC Traders",
 "email": "abc@gmail.com",
 "phone": "9876543210",
 "address": "Bangalore"
}
Orders API
Create Draft Order
POST /api/orders/

Example

{
 "dealer": 1
}
Add Order Item
POST /api/orderitems/

Example

{
 "order": 1,
 "product": 1,
 "quantity": 2,
 "unit_price": 50000
}
Confirm Order
POST /api/orders/{id}/confirm/

Example Response

{
 "message": "Order confirmed successfully"
}
Deliver Order
POST /api/orders/{id}/deliver/
Delete Order
DELETE /api/orders/{id}/

If confirmed, stock is restored.

Inventory API
List Inventory
GET /api/inventory/
Update Inventory
PUT /api/inventory/{id}/

Example

{
 "quantity": 50
}
5. Database Schema (Simplified)
Dealer
   │
   └── Orders
           │
           └── OrderItems
                    │
                    └── Product
                           │
                           └── Inventory

Relationships

Dealer → many Orders

Order → many OrderItems

Product → one Inventory