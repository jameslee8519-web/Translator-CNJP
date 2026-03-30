from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .config import settings
from .database import Base, engine, get_db
from .routers import glossary, history, models_router, translate

# テーブルを自動作成
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CNJP Translator API",
    description="中日双方向AI翻訳システム",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(translate.router, prefix="/api")
app.include_router(history.router, prefix="/api")
app.include_router(glossary.router, prefix="/api")
app.include_router(models_router.router, prefix="/api")


@app.get("/api/health")
def health_check(db: Session = Depends(get_db)):
    from .models import ModelConfig

    model_count = db.query(ModelConfig).count()
    return {
        "status": "ok",
        "version": "1.0.0",
        "model_configured": model_count > 0 or bool(settings.deepseek_api_key),
    }
