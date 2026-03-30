from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.sql import func

from .database import Base


class TranslationHistory(Base):
    __tablename__ = "translation_history"

    id = Column(Integer, primary_key=True, index=True)
    original_text = Column(Text, nullable=False)
    translated_text = Column(Text, nullable=False)
    # 人工修正後のテキスト
    revised_text = Column(Text, nullable=True)
    source_lang = Column(String(10), nullable=False)
    target_lang = Column(String(10), nullable=False)
    direction = Column(String(20), nullable=False)
    model_used = Column(String(200), nullable=False)
    style = Column(String(50), default="formal")
    elapsed_ms = Column(Integer, default=0)
    # 術語ヒットリスト（JSON文字列）
    glossary_hits = Column(Text, default="[]")
    is_revised = Column(Boolean, default=False)
    is_favorite = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class GlossaryEntry(Base):
    __tablename__ = "glossary_entries"

    id = Column(Integer, primary_key=True, index=True)
    zh_term = Column(String(500), nullable=False)
    ja_term = Column(String(500), nullable=False)
    category = Column(String(100), default="")
    # Trueの場合、AIに必ずこの訳語を使わせる
    is_forced = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    note = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ModelConfig(Base):
    __tablename__ = "model_configs"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    # プロバイダ: deepseek | ollama | openai
    provider = Column(String(50), nullable=False)
    base_url = Column(String(500), nullable=False)
    api_key = Column(String(500), default="")
    model_id = Column(String(200), nullable=False)
    is_default = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
