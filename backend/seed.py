import asyncio
import random
import os
from datetime import datetime
from faker import Faker
from sqlalchemy import text, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import AsyncSession

from models import User, Category, Product, Interaction, Review, Order, OrderItem, Base
from database import engine

fake = Faker()

def generate_users(n=100):
    users = []
    for _ in range(n):
        users.append(User(
            name=fake.name(),
            email=fake.unique.email(),
            password_hash="$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW", # bcrypt hash for "password"
            created_at=fake.date_time_between(start_date="-1y", end_date="now")
        ))
    return users

def generate_categories():
    categories_data = ['Electronics', 'Clothing', 'Home & Kitchen', 'Sports', 'Books', 'Toys', 'Beauty', 'Health', 'Automotive', 'Garden']
    categories = []
    for name in categories_data:
        categories.append(Category(name=name))
    return categories

def generate_products(categories, n=500):
    products = []
    for _ in range(n):
        category = random.choice(categories)
        products.append(Product(
            name=fake.catch_phrase(),
            description=fake.text(max_nb_chars=200),
            category_id=category.id,
            price=round(random.uniform(10.0, 500.0), 2),
            image_url=fake.image_url(width=640, height=480),
            tags=f"{fake.word()},{fake.word()},{fake.word()}",
            embedding=[random.uniform(-1, 1) for _ in range(384)], # Fake random embedding
            created_at=fake.date_time_between(start_date="-1y", end_date="now")
        ))
    return products

def generate_interactions(users, products, n=2000):
    interactions = []
    types = ['view', 'click', 'add_to_cart', 'purchase', 'rating']
    weights = [0.5, 0.25, 0.1, 0.05, 0.1]
    for _ in range(n):
        user = random.choice(users)
        product = random.choice(products)
        itype = random.choices(types, weights=weights)[0]
        rating = None
        if itype == 'rating':
            rating = float(random.randint(1, 5))
        interactions.append(Interaction(
            user_id=user.id,
            product_id=product.id,
            interaction_type=itype,
            rating=rating,
            timestamp=fake.date_time_between(start_date=user.created_at, end_date="now")
        ))
    return interactions

async def seed():
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    print(f"Connecting to database with engine {engine.url}...")
    
    async with engine.begin() as conn:
        print("Recreating schema...")
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with async_session() as session:
        print(f"Generating 100 Users...")
        users = generate_users(100)
        session.add_all(users)
        await session.commit()
        
        print("Generating 10 Categories...")
        categories = generate_categories()
        session.add_all(categories)
        await session.commit()
        
        result = await session.execute(select(Category))
        categories = result.scalars().all()

        print("Generating 500 Products...")
        products = generate_products(categories, 500)
        session.add_all(products)
        await session.commit()

        result = await session.execute(select(User))
        users = result.scalars().all()
        
        result = await session.execute(select(Product))
        products = result.scalars().all()

        print("Generating 2500 Interactions...")
        interactions = generate_interactions(users, products, 2500)
        session.add_all(interactions)
        await session.commit()
        
        print("Seeding Complete.")

if __name__ == "__main__":
    asyncio.run(seed())
