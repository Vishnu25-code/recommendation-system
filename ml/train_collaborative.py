import os
import pandas as pd
from sqlalchemy import create_engine
from surprise import Dataset, Reader, SVD
import joblib

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///../backend/recommender.db")
engine = create_engine(DATABASE_URL)

def train_model():
    print("Fetching interactions...")
    query = """
    SELECT user_id, product_id, rating, interaction_type 
    FROM interactions
    """
    df = pd.read_sql(query, engine)
    
    if df.empty:
        print("No interaction data found. Run backend seeder first.")
        return

    # Implicit to explicit feedback logic
    weight_map = {
        'view': 1.0, 
        'click': 2.0, 
        'add_to_cart': 3.0, 
        'purchase': 4.0
    }
    
    # Fill None ratings with mapped weights
    df['score'] = df.apply(
        lambda row: row['rating'] if pd.notnull(row['rating']) else weight_map.get(row['interaction_type'], 1.0),
        axis=1
    )
    
    # Aggregate scores (max if multiple)
    df_agg = df.groupby(['user_id', 'product_id'])['score'].max().reset_index()
    
    # Limit score to max 5.0 for surprise scale
    df_agg['score'] = df_agg['score'].clip(upper=5.0)
    
    reader = Reader(rating_scale=(1, 5))
    data = Dataset.load_from_df(df_agg[['user_id', 'product_id', 'score']], reader)
    
    trainset = data.build_full_trainset()
    
    print("Training SVD Collaborative Filter...")
    algo = SVD(n_factors=100, n_epochs=20, random_state=42)
    algo.fit(trainset)
    
    os.makedirs('models', exist_ok=True)
    joblib.dump(algo, 'models/svd_model.pkl')
    print("SVD Model trained and saved to models/svd_model.pkl")

if __name__ == "__main__":
    train_model()
