import json
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import TranslationHistory
from ..schemas import HistoryItem, HistoryListResponse, ReviseRequest

router = APIRouter()


def _parse_glossary_hits(hits_str: str) -> list[str]:
    try:
        return json.loads(hits_str) if hits_str else []
    except Exception:
        return []


def _to_history_item(h: TranslationHistory) -> HistoryItem:
    return HistoryItem(
        id=h.id,
        original_text=h.original_text,
        translated_text=h.translated_text,
        revised_text=h.revised_text,
        source_lang=h.source_lang,
        target_lang=h.target_lang,
        direction=h.direction,
        model_used=h.model_used,
        style=h.style,
        elapsed_ms=h.elapsed_ms,
        glossary_hits=_parse_glossary_hits(h.glossary_hits),
        is_revised=h.is_revised,
        is_favorite=h.is_favorite,
        created_at=h.created_at,
    )


@router.get("/history", response_model=HistoryListResponse)
def list_history(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    direction: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(TranslationHistory)

    if search:
        query = query.filter(
            TranslationHistory.original_text.contains(search)
            | TranslationHistory.translated_text.contains(search)
        )
    if direction:
        query = query.filter(TranslationHistory.direction == direction)

    total = query.count()
    items = (
        query.order_by(TranslationHistory.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    return HistoryListResponse(
        items=[_to_history_item(h) for h in items],
        total=total,
        page=page,
        limit=limit,
    )


@router.get("/history/{history_id}", response_model=HistoryItem)
def get_history(history_id: int, db: Session = Depends(get_db)):
    h = db.query(TranslationHistory).filter(TranslationHistory.id == history_id).first()
    if not h:
        raise HTTPException(status_code=404, detail="履歴が見つかりません")
    return _to_history_item(h)


@router.post("/history/{history_id}/revise", response_model=HistoryItem)
def revise_history(history_id: int, request: ReviseRequest, db: Session = Depends(get_db)):
    h = db.query(TranslationHistory).filter(TranslationHistory.id == history_id).first()
    if not h:
        raise HTTPException(status_code=404, detail="履歴が見つかりません")
    h.revised_text = request.revised_text
    h.is_revised = True
    db.commit()
    db.refresh(h)
    return _to_history_item(h)


@router.post("/history/{history_id}/favorite")
def toggle_favorite(history_id: int, db: Session = Depends(get_db)):
    h = db.query(TranslationHistory).filter(TranslationHistory.id == history_id).first()
    if not h:
        raise HTTPException(status_code=404, detail="履歴が見つかりません")
    h.is_favorite = not h.is_favorite
    db.commit()
    return {"is_favorite": h.is_favorite}


@router.delete("/history/{history_id}")
def delete_history(history_id: int, db: Session = Depends(get_db)):
    h = db.query(TranslationHistory).filter(TranslationHistory.id == history_id).first()
    if not h:
        raise HTTPException(status_code=404, detail="履歴が見つかりません")
    db.delete(h)
    db.commit()
    return {"message": "削除しました"}
