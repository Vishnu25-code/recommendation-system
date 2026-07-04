# End-to-End E-commerce Recommendation System

A fully-working e-commerce recommendation web application containing a hybrid machine learning engine.

## Features Built
- **Database**: PostgreSQL with `pgvector` for hyper-efficient similarity metrics natively.
- **Backend**: FastAPI implementing async database connectivity. Exposes Auth, Content, Interactions and Recommendation endpoints.
- **Machine Learning**: 
  - Collaborative Filtering: Matrix Factorization via `scikit-surprise` (SVD) tracking user/item preferences.
  - Content-based Filtering: Dense Embeddings generated using `sentence-transformers` loaded directly into `pgvector` SQL column.
  - Hybrid Config: Alpha tuning logic weighing the content vs collaborative predictions dynamically.
- **Frontend Client**: Next-generation Vite React frontend with glassmorphism style components and responsive carousels for rendering engine suggestions.

## Setup Instructions

### 1) Start the Database (Postgres vector) & Redis
```bash
docker-compose up -d db redis
```

### 2) Set up Backend and Seeder Script
```bash
cd backend
python -m venv venv
source venv/bin/activate  # (On Windows: venv\Scripts\activate)
pip install -r requirements.txt

# Run the artificial seeder script.
# This generates 100 users, 500 products, and 2,500 interactions.
python seed.py

# Launch the FastAPI web server
uvicorn main:app --reload
```

### 3) Train the Machine Learning System (Offline)
```bash
cd ml
pip install -r requirements.txt

# Train the collaborative Surprise SVD model
python train_collaborative.py

# Compute and inject dense vector embeddings into pgvector
python compute_embeddings.py

# Optional: Run evaluation metrics tool (Precision@K, RMSE etc)
python evaluate.py
```

### 4) Expose Frontend Client
```bash
cd frontend
npm install
npm run dev
```

Browse to `http://localhost:5173`. You can log in using any email that was artificially seeded into the database, utilizing the default password `"password"`.
