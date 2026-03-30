import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import ModelConfig, TranslationHistory
from ..schemas import DetectLanguageRequest, TranslateRequest, TranslateResponse
from ..services.language_detector import detect_language, get_translation_direction
from ..services.translator import translate_text

router = APIRouter()


@router.post("/translate", response_model=TranslateResponse)
async def translate(request: TranslateRequest, db: Session = Depends(get_db)):
    if not request.text or not request.text.strip():
        raise HTTPException(status_code=400, detail="翻訳テキストが空です")

    source_lang, target_lang = get_translation_direction(request.text, request.direction)

    model_config = None
    if request.model_id:
        model_config = db.query(ModelConfig).filter(ModelConfig.id == request.model_id).first()

    try:
        translated_text, model_name, elapsed_ms, glossary_hits = await translate_text(
            text=request.text,
            source_lang=source_lang,
            target_lang=target_lang,
            style=request.style,
            model_config=model_config,
            db=db,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"翻訳エラー: {str(e)}")

    history = TranslationHistory(
        original_text=request.text,
        translated_text=translated_text,
        source_lang=source_lang,
        target_lang=target_lang,
        direction=f"{source_lang}2{target_lang}",
        model_used=model_name,
        style=request.style,
        elapsed_ms=elapsed_ms,
        glossary_hits=json.dumps(glossary_hits, ensure_ascii=False),
    )
    db.add(history)
    db.commit()
    db.refresh(history)

    return TranslateResponse(
        id=history.id,
        original_text=history.original_text,
        translated_text=history.translated_text,
        source_lang=history.source_lang,
        target_lang=history.target_lang,
        direction=history.direction,
        model_used=history.model_used,
        style=history.style,
        elapsed_ms=history.elapsed_ms,
        glossary_hits=glossary_hits,
        created_at=history.created_at,
    )


@router.post("/detect-language")
async def detect_language_endpoint(request: DetectLanguageRequest):
    lang = detect_language(request.text)
    lang_names = {"zh": "中文", "ja": "日本語", "unknown": "不明"}
    return {"language": lang, "language_name": lang_names.get(lang, lang)}
