from fastapi import APIRouter, BackgroundTasks
import subprocess
import os

router = APIRouter(prefix="/admin", tags=["Admin"])
ML_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ml"))

def run_retrain():
    try:
        print("Starting collaborative filtering training...")
        subprocess.run(["python", os.path.join(ML_DIR, "train_collaborative.py")], check=True)
        print("Starting embeddings recomputation...")
        subprocess.run(["python", os.path.join(ML_DIR, "compute_embeddings.py")], check=True)
        print("Retraining sequence complete.")
    except Exception as e:
        print(f"Error during retraining: {e}")

@router.post("/retrain")
async def trigger_retrain(background_tasks: BackgroundTasks):
    background_tasks.add_task(run_retrain)
    return {"message": "Retraining triggered in the background. It will process interactions and products asynchronously."}

@router.get("/metrics")
async def get_metrics():
    try:
        eval_script = os.path.join(ML_DIR, "evaluate.py")
        result = subprocess.run(
            ["python", eval_script], 
            capture_output=True, 
            text=True, 
            check=True
        )
        return {"metrics": result.stdout}
    except subprocess.CalledProcessError as e:
        return {"error": e.stderr}
    except Exception as e:
        return {"error": str(e)}

def setup_scheduler():
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
        scheduler = BackgroundScheduler()
        # Scheduled job every 24 hours
        scheduler.add_job(run_retrain, 'interval', hours=24)
        scheduler.start()
        print("APScheduler background scheduler started.")
    except ImportError:
        print("APScheduler not found. Periodic retraining disabled. Please install apscheduler if needed.")
