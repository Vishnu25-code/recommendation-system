import os
import pandas as pd
from sqlalchemy import create_engine
from surprise import Dataset, Reader, SVD
from surprise.model_selection import split, accuracy

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///../backend/recommender.db")
engine = create_engine(DATABASE_URL)

def evaluate_collaborative():
    query = """
    SELECT user_id, product_id, rating, interaction_type 
    FROM interactions
    """
    df = pd.read_sql(query, engine)
    
    if df.empty:
        print("No interaction data found for evaluation.")
        return

    weight_map = {'view': 1.0, 'click': 2.0, 'add_to_cart': 3.0, 'purchase': 4.0}
    df['score'] = df.apply(
        lambda row: row['rating'] if pd.notnull(row['rating']) else weight_map.get(row['interaction_type'], 1.0),
        axis=1
    )
    df_agg = df.groupby(['user_id', 'product_id'])['score'].max().reset_index()
    df_agg['score'] = df_agg['score'].clip(upper=5.0)

    reader = Reader(rating_scale=(1, 5))
    data = Dataset.load_from_df(df_agg[['user_id', 'product_id', 'score']], reader)
    
    print("Splitting train/test 80/20...")
    trainset, testset = split.train_test_split(data, test_size=0.2, random_state=42)
    algo = SVD(n_factors=100, n_epochs=20, random_state=42)
    
    print("Training SVD on set...")
    algo.fit(trainset)
    
    print("Testing SVD...")
    predictions = algo.test(testset)
    
    rmse = accuracy.rmse(predictions, verbose=False)
    mae = accuracy.mae(predictions, verbose=False)
    
    print(f"\n--- Evaluation Results ---")
    print(f"RMSE: {rmse:.4f}")
    print(f"MAE:  {mae:.4f}")

if __name__ == "__main__":
    evaluate_collaborative()
