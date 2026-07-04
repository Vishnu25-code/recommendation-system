from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text
import os
import joblib
import json
import numpy as np
from scipy.spatial.distance import cosine

from database import get_db
from models import User, Product, Interaction
import schemas

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])

svd_model = None

def get_svd_model():
    global svd_model
    if svd_model is None:
        model_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ml", "models", "svd_model.pkl"))
        if os.path.exists(model_path):
            try:
                svd_model = joblib.load(model_path)
            except Exception as e:
                print(f"Could not load SVD model: {e}")
    return svd_model

@router.get("/trending", response_model=list[schemas.ProductResponse])
async def get_trending_recommendations(db: AsyncSession = Depends(get_db)):
    sql = text("""
        SELECT p.*, COUNT(i.id) as interaction_count
        FROM products p
        LEFT JOIN interactions i ON p.id = i.product_id
        GROUP BY p.id
        ORDER BY interaction_count DESC
        LIMIT 10
    """)
    result = await db.execute(sql)
    return result.mappings().all()

@router.get("/similar/{product_id}", response_model=list[schemas.ProductResponse])
async def get_similar_products(product_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product))
    all_products = result.scalars().all()
    
    target_product = next((p for p in all_products if p.id == product_id), None)
    if not target_product or not target_product.embedding:
        return []
    
    target_emb = np.array(json.loads(target_product.embedding) if isinstance(target_product.embedding, str) else target_product.embedding)
    
    scored = []
    for p in all_products:
        if p.id == product_id or not p.embedding:
            continue
        p_emb = np.array(json.loads(p.embedding) if isinstance(p.embedding, str) else p.embedding)
        # Cosine distance returns 0 for identical, 1 for orthogonal. Similarity is 1 - distance.
        # Handle zero vectors to avoid division by zero
        if np.any(target_emb) and np.any(p_emb):
            sim = 1 - cosine(target_emb, p_emb)
        else:
            sim = 0
        scored.append((sim, p))
        
    scored.sort(key=lambda x: x[0], reverse=True)
    return [p for score, p in scored[:10]]

@router.get("/user/{user_id}", response_model=list[schemas.ProductResponse])
async def get_hybrid_recommendations(user_id: int, alpha: float = 0.5, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product))
    all_products = result.scalars().all()
    
    sql_recent = text("""
        SELECT p.embedding
        FROM interactions i
        JOIN products p ON i.product_id = p.id
        WHERE i.user_id = :uid AND p.embedding IS NOT NULL
        ORDER BY i.timestamp DESC
        LIMIT 1
    """)
    recent_res = await db.execute(sql_recent, {"uid": user_id})
    recent_embedding_row = recent_res.first()
    
    algo = get_svd_model()
    if algo is None and recent_embedding_row is None:
        return await get_trending_recommendations(db)
        
    content_scores = {}
    if recent_embedding_row is not None and alpha < 1.0:
        emb_val = recent_embedding_row[0]
        target_emb = np.array(json.loads(emb_val) if isinstance(emb_val, str) else emb_val)
        
        for p in all_products:
            if not p.embedding:
                continue
            p_emb = np.array(json.loads(p.embedding) if isinstance(p.embedding, str) else p.embedding)
            if np.any(target_emb) and np.any(p_emb):
                sim = 1 - cosine(target_emb, p_emb)
            else:
                sim = 0
            content_scores[p.id] = sim
            
    scored_products = []
    for product in all_products:
        c_score = 0
        if algo:
            try:
                pred = algo.predict(uid=user_id, iid=product.id)
                c_score = (pred.est - 1) / 4.0
            except:
                pass
        
        cont_score = content_scores.get(product.id, 0)
        final_score = alpha * c_score + (1 - alpha) * float(cont_score)
        scored_products.append((final_score, product))
        
    scored_products.sort(key=lambda x: x[0], reverse=True)
    return [p for score, p in scored_products[:10]]
