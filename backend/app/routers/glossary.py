from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import GlossaryEntry
from ..schemas import GlossaryEntryCreate, GlossaryEntryResponse, GlossaryEntryUpdate

router = APIRouter()


@router.get("/glossary", response_model=List[GlossaryEntryResponse])
def list_glossary(
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    db: Session = Depends(get_db),
):
    query = db.query(GlossaryEntry)
    if search:
        query = query.filter(
            GlossaryEntry.zh_term.contains(search) | GlossaryEntry.ja_term.contains(search)
        )
    if category:
        query = query.filter(GlossaryEntry.category == category)
    if is_active is not None:
        query = query.filter(GlossaryEntry.is_active == is_active)
    return query.order_by(GlossaryEntry.created_at.desc()).all()


@router.post("/glossary", response_model=GlossaryEntryResponse)
def create_glossary(entry: GlossaryEntryCreate, db: Session = Depends(get_db)):
    db_entry = GlossaryEntry(**entry.model_dump())
    db.add(db_entry)
    db.commit()
    db.refresh(db_entry)
    return db_entry


@router.put("/glossary/{entry_id}", response_model=GlossaryEntryResponse)
def update_glossary(entry_id: int, entry: GlossaryEntryUpdate, db: Session = Depends(get_db)):
    db_entry = db.query(GlossaryEntry).filter(GlossaryEntry.id == entry_id).first()
    if not db_entry:
        raise HTTPException(status_code=404, detail="術語が見つかりません")
    for key, value in entry.model_dump(exclude_none=True).items():
        setattr(db_entry, key, value)
    db.commit()
    db.refresh(db_entry)
    return db_entry


@router.delete("/glossary/{entry_id}")
def delete_glossary(entry_id: int, db: Session = Depends(get_db)):
    db_entry = db.query(GlossaryEntry).filter(GlossaryEntry.id == entry_id).first()
    if not db_entry:
        raise HTTPException(status_code=404, detail="術語が見つかりません")
    db.delete(db_entry)
    db.commit()
    return {"message": "削除しました"}
