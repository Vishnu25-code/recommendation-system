import os
import pandas as pd
from sqlalchemy import create_engine, text
from sentence_transformers import SentenceTransformer

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///../backend/recommender.db")
engine = create_engine(DATABASE_URL)

def main():
    print("Loading Sentence Transformer (all-MiniLM-L6-v2, 384 dims)...")
    model = SentenceTransformer('all-MiniLM-L6-v2')

    print("Fetching products and categories...")
    query = """
    SELECT p.id, p.name, p.description, p.tags, c.name as category_name
    FROM products p
    JOIN categories c ON p.category_id = c.id
    """
    df = pd.read_sql(query, engine)
    
    if df.empty:
        print("No products found.")
        return

    # Create a dense representation of the product 
    df['tags'] = df['tags'].fillna('')
    df['description'] = df['description'].fillna('')
    df['combined_text'] = df['name'] + ". Category: " + df['category_name'] + ". Tags: " + df['tags'] + ". " + df['description']
    
    print(f"Computing embeddings for {len(df)} products (This might take a minute)...")
    embeddings = model.encode(df['combined_text'].tolist(), show_progress_bar=True)
    
    print("Updating embeddings in database...")
    with engine.begin() as conn:
        for idx, row in df.iterrows():
            emb_list = embeddings[idx].tolist()
            emb_str = "[" + ",".join(map(str, emb_list)) + "]"
            
            update_sql = text("UPDATE products SET embedding = :emb WHERE id = :pid")
            conn.execute(update_sql, {"emb": emb_str, "pid": row['id']})
            
    print("Embeddings updated successfully.")

if __name__ == "__main__":
    main()
