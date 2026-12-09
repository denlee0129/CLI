import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError 

load_dotenv()


def get_engine():
    """Create and return a SQLAlchemy engine from DATABASE_URL."""
    url = os.getenv("DATABASE_URL")
    if not url:
        raise ValueError("DATABASE_URL environment variable is not set")
    return create_engine(url)
       
def store_report(engine):
    """Print counts, the catalog, and the top 3 customers."""
    with engine.connect() as conn:
       users_count = conn.execute(
            text("SELECT COUNT(*) FROM users")
        ).scalar()
       products_count = conn.execute(
            text("SELECT COUNT(*) FROM products")
        ).scalar()
       orders_count = conn.execute(
            text("SELECT COUNT(*) FROM orders")
        ).scalar()
       print("Users:", users_count)
       print("Products:", products_count)
       print("Orders:", orders_count)


       result = conn.execute(
        text("select name, price, stock from products order by name"))
       print("PRODUCT CATALOG:")
       for row in result:
           print(row)
       customers = conn.execute(
        text("select email, sum(quantity) from users as u inner join orders as o on o.user_id = u.id group by user_id, email order by sum(quantity) desc limit 3"))
       print("TOP 3 CUSTOMERS:")
       for row in customers:
           print(row)
      
def add_product(engine, name, category, price, stock):
    """INSERT a product and return its new id."""
    with engine.begin() as conn:   # begin() commits automatically at the end
        result = conn.execute(
            text("insert into products(name, category, price, stock) values(:name, :category, :price, :stock) returning id")
            , {"name": name, "category": category, "price": price, "stock": stock})
        return result.scalar()
    if quantity <= 0:
        raise ValueError("Quantity must be positive")

def place_order(engine, email, product_name, quantity):
    """Create an order and decrement stock in one transaction."""
    if quantity <= 0:
     raise ValueError("Quantity must be positive")
    
    with engine.begin() as conn:
       result = conn.execute(
           text("select id from users where email = :email"), {"email": email})
       user_id = result.scalar()
       if user_id is None:
           raise ValueError("User not found")
       result = conn.execute(
         text("select id, stock from products where name = :name"), {"name": product_name})
       product = result.fetchone()
       if product is None:
             raise ValueError("Product not found")
       product_id = product.id
       if product.stock < quantity:
         raise ValueError("Not enough stock")
       conn.execute(
           text("insert into orders(user_id, product_id, quantity) values (:user_id, :product_id, :quantity)"),
           {"user_id": user_id, "product_id": product_id, "quantity": quantity})
       conn.execute(
           text("update products set stock = stock - :quantity where id = :product_id"), 
           {"quantity": quantity, "product_id": product_id})
def main():
    try:

        engine = get_engine()
        with engine.connect() as conn:
            conn.execute(text("select 1"))
    except ValueError:
        print("Error: DATABASE_URL is missing. Check your .env file.")
        return

    except SQLAlchemyError:
        print("Error: Could not connect to the database.")
        return

    while True:
        print("\n=== STORE MENU ===")
        print("1. Store report")
        print("2. Add product")
        print("3. Place order")
        print("0. Exit")
        choice = input("Choose an option: ")
        if choice == "1":
            store_report(engine)
        elif choice == "2":
            name = input("Product name: ")
            category = input("Category: ")
            price = float(input("Price: "))
            stock = int(input("Stock: "))
            product_id = add_product(engine, name, category, price, stock)
            print("Product added! ID", product_id)
        elif choice == "0":
            print ("Goodbye")
            break
        elif choice == "3":
            email = input("User email:")
            product_name = input("Product name")
            quantity = int(input("Quantity: "))
            place_order(engine, email, product_name, quantity)
            print("Order placed successfully!")
        else:
            print("Invalid option. Try again.")         
if __name__ == "__main__":
    main()
   