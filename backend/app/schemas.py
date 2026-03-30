from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


# ─── 翻訳リクエスト/レスポンス ───────────────────────────────────────

class TranslateRequest(BaseModel):
    text: str
    # 翻訳方向: auto | zh2ja | ja2zh
    direction: str = "auto"
    # スタイル: formal | casual | direct
    style: str = "formal"
    model_id: Optional[int] = None


class TranslateResponse(BaseModel):
    id: int
    original_text: str
    translated_text: str
    source_lang: str
    target_lang: str
    direction: str
    model_used: str
    style: str
    elapsed_ms: int
    glossary_hits: List[str]
    created_at: datetime

    class Config:
        from_attributes = True


class DetectLanguageRequest(BaseModel):
    text: str


# ─── 翻訳履歴 ───────────────────────────────────────────────────────

class HistoryItem(BaseModel):
    id: int
    original_text: str
    translated_text: str
    revised_text: Optional[str]
    source_lang: str
    target_lang: str
    direction: str
    model_used: str
    style: str
    elapsed_ms: int
    glossary_hits: List[str]
    is_revised: bool
    is_favorite: bool
    created_at: datetime

    class Config:
        from_attributes = True


class HistoryListResponse(BaseModel):
    items: List[HistoryItem]
    total: int
    page: int
    limit: int


class ReviseRequest(BaseModel):
    revised_text: str


# ─── 術語ライブラリ ──────────────────────────────────────────────────

class GlossaryEntryCreate(BaseModel):
    zh_term: str
    ja_term: str
    category: str = ""
    is_forced: bool = False
    is_active: bool = True
    note: str = ""


class GlossaryEntryUpdate(BaseModel):
    zh_term: Optional[str] = None
    ja_term: Optional[str] = None
    category: Optional[str] = None
    is_forced: Optional[bool] = None
    is_active: Optional[bool] = None
    note: Optional[str] = None


class GlossaryEntryResponse(BaseModel):
    id: int
    zh_term: str
    ja_term: str
    category: str
    is_forced: bool
    is_active: bool
    note: str
    created_at: datetime

    class Config:
        from_attributes = True


# ─── モデル設定 ──────────────────────────────────────────────────────

class ModelConfigCreate(BaseModel):
    name: str
    provider: str
    base_url: str
    api_key: str = ""
    model_id: str
    is_default: bool = False
    is_active: bool = True


class ModelConfigUpdate(BaseModel):
    name: Optional[str] = None
    provider: Optional[str] = None
    base_url: Optional[str] = None
    api_key: Optional[str] = None
    model_id: Optional[str] = None
    is_default: Optional[bool] = None
    is_active: Optional[bool] = None


class ModelConfigResponse(BaseModel):
    id: int
    name: str
    provider: str
    base_url: str
    api_key: str
    model_id: str
    is_default: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ModelTestResponse(BaseModel):
    success: bool
    message: str
    elapsed_ms: int
