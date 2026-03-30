import time
from typing import List

import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ModelConfig
from ..schemas import ModelConfigCreate, ModelConfigResponse, ModelConfigUpdate, ModelTestResponse

router = APIRouter()


@router.get("/models", response_model=List[ModelConfigResponse])
def list_models(db: Session = Depends(get_db)):
    return db.query(ModelConfig).filter(ModelConfig.is_active == True).all()


@router.post("/models", response_model=ModelConfigResponse)
def create_model(model: ModelConfigCreate, db: Session = Depends(get_db)):
    # デフォルトに設定する場合、他のモデルのデフォルトを解除する
    if model.is_default:
        db.query(ModelConfig).update({"is_default": False})
    db_model = ModelConfig(**model.model_dump())
    db.add(db_model)
    db.commit()
    db.refresh(db_model)
    return db_model


@router.put("/models/{model_id}", response_model=ModelConfigResponse)
def update_model(model_id: int, model: ModelConfigUpdate, db: Session = Depends(get_db)):
    db_model = db.query(ModelConfig).filter(ModelConfig.id == model_id).first()
    if not db_model:
        raise HTTPException(status_code=404, detail="モデルが見つかりません")

    if model.is_default:
        db.query(ModelConfig).update({"is_default": False})

    for key, value in model.model_dump(exclude_none=True).items():
        setattr(db_model, key, value)
    db.commit()
    db.refresh(db_model)
    return db_model


@router.delete("/models/{model_id}")
def delete_model(model_id: int, db: Session = Depends(get_db)):
    db_model = db.query(ModelConfig).filter(ModelConfig.id == model_id).first()
    if not db_model:
        raise HTTPException(status_code=404, detail="モデルが見つかりません")
    db.delete(db_model)
    db.commit()
    return {"message": "削除しました"}


@router.post("/models/{model_id}/test", response_model=ModelTestResponse)
async def test_model(model_id: int, db: Session = Depends(get_db)):
    db_model = db.query(ModelConfig).filter(ModelConfig.id == model_id).first()
    if not db_model:
        raise HTTPException(status_code=404, detail="モデルが見つかりません")

    base_url = db_model.base_url
    if db_model.provider == "ollama" and not base_url.rstrip("/").endswith("/v1"):
        base_url = base_url.rstrip("/") + "/v1"

    start = time.time()
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                f"{base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {db_model.api_key or 'none'}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": db_model.model_id,
                    "messages": [{"role": "user", "content": "Hello"}],
                    "max_tokens": 10,
                },
            )
            response.raise_for_status()
            elapsed_ms = int((time.time() - start) * 1000)
            return ModelTestResponse(success=True, message="接続成功", elapsed_ms=elapsed_ms)
    except Exception as e:
        elapsed_ms = int((time.time() - start) * 1000)
        return ModelTestResponse(success=False, message=str(e), elapsed_ms=elapsed_ms)
