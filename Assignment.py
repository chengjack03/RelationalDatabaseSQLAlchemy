# Import necessary modules from SQLAlchemy
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Boolean, select
from sqlalchemy.orm import DeclarativeBase, Session, Mapped, mapped_column, relationship
from typing import List, Optional

#Part 1: Setup
engine = create_engine('sqlite:///shop.db')


class Base(DeclarativeBase):
    pass


#Part 2: Define Tables
class User(Base):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)

#One User to Many Orders relationship
    orders: Mapped[List["Order"]] = relationship(back_populates="user")
    
    
#Product Table
class Product(Base):
    __tablename__ = 'products'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[int] = mapped_column(nullable=False)
    
#One Product to Many Orders relationship
    orders: Mapped[List["Order"]] = relationship(back_populates="product")
    
    
#Order Table
class Order(Base):
    __tablename__ = 'orders'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'), nullable=False)
    product_id: Mapped[int] = mapped_column(ForeignKey('products.id'), nullable=False)
    quantity: Mapped[int] = mapped_column(nullable=False)
    
#Relationships
    user: Mapped["User"] = relationship(back_populates="orders")
    product: Mapped["Product"] = relationship(back_populates="orders")
    
    
#Part 3: Create Tables
Base.metadata.create_all(engine)

# Create a session
session = Session(engine)


#Part 4: Insert Sample Data
#Add at least 2 users, 3 products, and 4 orders with different quantities

# Create sample users
user1 = User(name="Alice", email="alice@example.com")
user2 = User(name="Bob", email="bob@example.com")
session.add_all([user1, user2])
session.commit()

# Create sample products
product1 = Product(name="Laptop", price=1000)
product2 = Product(name="Mouse", price=25)
product3 = Product(name="Keyboard", price=75)
session.add_all([product1, product2, product3])
session.commit()

# Create sample orders
order1 = Order(user_id=user1.id, product_id=product1.id, quantity=1)
order2 = Order(user_id=user1.id, product_id=product2.id, quantity=2)
order3 = Order(user_id=user2.id, product_id=product3.id, quantity=1)
order4 = Order(user_id=user2.id, product_id=product1.id, quantity=1)
    
session.add_all([order1, order2, order3, order4])
session.commit()
    
    
#Part 5: Query Data
#Retrieve all users and print their information.
#Retrieve all products and print their name and price.
#Retrieve all orders, showing the user’s name, product name, and quantity.
#Update a product’s price.
#Delete a user by ID.

# 1. Retrieve all users and print their information
query = select(User)
users = session.execute(query).scalars().all()
for user in users:
    print(f"User ID: {user.id}, Name: {user.name}, Email: {user.email}")

# 2. Retrieve all products and print their name and price
query = select(Product)
products = session.execute(query).scalars().all()
for product in products:
    print(f"Product Name: {product.name}, Price: {product.price}")

# 3. Retrieve all orders, showing the user’s name, product name, and quantity
query = select(Order)
orders = session.execute(query).scalars().all()
for order in orders:
    print(f"User: {order.user.name}, Product: {order.product.name}, Quantity: {order.quantity}")

# 4. Update a product’s price
query = select(Product).where(Product.name == "Mouse")
product_to_update = session.execute(query).scalars().first()
old_price = product_to_update.price
product_to_update.price = 30
session.commit()
print(f"Updated Product: {product_to_update.name}, New Price: {product_to_update.price}")

# 4. Delete a user by ID
query = select(User).where(User.id == 2)
user_to_delete = session.execute(query).scalars().first()
if user_to_delete:
    print(f"Deleting User: {user_to_delete.name}")
    session.delete(user_to_delete)
    session.commit()
    print(f"Deleted User: {user_to_delete.name} successfully.")
else:
    print("User not found.")

session.close()