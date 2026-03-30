import time
from typing import Optional

import httpx
from sqlalchemy.orm import Session

from ..config import settings
from ..models import GlossaryEntry, ModelConfig

# 翻訳スタイルの指示文
STYLE_INSTRUCTIONS: dict[str, str] = {
    "formal": "ビジネス敬語（丁寧語・敬語）を使用し、フォーマルで礼儀正しい表現を心がけてください。",
    "casual": "自然な日常表現を使用してください。敬語は不要で、読みやすさを優先してください。",
    "direct": "できるだけ原文に忠実に、簡潔に直訳してください。意訳は最小限にとどめてください。",
}


def _build_glossary_prompt(glossary_entries: list[GlossaryEntry]) -> str:
    """術語リストからプロンプト文を生成する"""
    if not glossary_entries:
        return ""

    lines = ["以下の術語対照表を必ず参照し、指定の訳語を使用してください："]
    for entry in glossary_entries:
        force_mark = "【必須】" if entry.is_forced else ""
        lines.append(f"  {force_mark}「{entry.zh_term}」→「{entry.ja_term}」")

    return "\n".join(lines)


def _build_system_prompt(
    source_lang: str, target_lang: str, style: str, glossary_text: str
) -> str:
    """翻訳用システムプロンプトを構築する"""
    lang_map = {"zh": "中国語", "ja": "日本語"}
    source_name = lang_map.get(source_lang, source_lang)
    target_name = lang_map.get(target_lang, target_lang)
    style_instruction = STYLE_INSTRUCTIONS.get(style, STYLE_INSTRUCTIONS["formal"])

    prompt = f"""あなたはプロの{source_name}→{target_name}翻訳者です。以下のルールに厳密に従って翻訳してください：

1. 入力テキストを{target_name}に翻訳してください。
2. {style_instruction}
3. 翻訳文のみを出力し、説明・注釈・原文の引用は一切不要です。
4. 数字、型番、URLなどの固有表現は原則そのまま保持してください。
5. 会社名・製品名・ブランド名は原則そのまま保持してください。"""

    if glossary_text:
        prompt += f"\n\n{glossary_text}"

    return prompt


def _get_model_params(
    model_config: Optional[ModelConfig],
) -> tuple[str, str, str, str]:
    """
    モデル設定から (base_url, api_key, model_id, model_name) を返す。
    設定がない場合は環境変数のデフォルト値を使用する。
    """
    if model_config is not None:
        base_url = model_config.base_url
        # Ollama はOpenAI互換エンドポイントを使用
        if model_config.provider == "ollama" and not base_url.rstrip("/").endswith("/v1"):
            base_url = base_url.rstrip("/") + "/v1"
        return base_url, model_config.api_key or "none", model_config.model_id, model_config.name

    # 環境変数のデフォルト設定を使用
    _placeholder_keys = {
        "your-deepseek-api-key-here",
        "your-api-key-here",
        "",
        "none",
    }
    if settings.ai_provider == "ollama":
        base_url = settings.ollama_base_url.rstrip("/") + "/v1"
        return base_url, "ollama", settings.ollama_model, settings.ollama_model
    else:
        # DeepSeek または OpenAI互換
        if not settings.deepseek_api_key or settings.deepseek_api_key in _placeholder_keys:
            raise ValueError(
                "APIキーが設定されていません。"
                "「モデル設定」ページでモデルを追加し、有効なAPIキーを入力してください。"
            )
        return (
            settings.deepseek_base_url,
            settings.deepseek_api_key,
            settings.deepseek_model,
            settings.deepseek_model,
        )


async def translate_text(
    text: str,
    source_lang: str,
    target_lang: str,
    style: str,
    model_config: Optional[ModelConfig],
    db: Session,
) -> tuple[str, str, int, list[str]]:
    """
    テキストを翻訳する。
    戻り値: (translated_text, model_name, elapsed_ms, glossary_hits)
    """
    # アクティブな術語エントリを取得
    glossary_entries = db.query(GlossaryEntry).filter(GlossaryEntry.is_active == True).all()

    # 入力テキストにマッチする術語を特定
    glossary_hits: list[str] = []
    active_glossary: list[GlossaryEntry] = []
    for entry in glossary_entries:
        if source_lang == "zh" and entry.zh_term in text:
            glossary_hits.append(entry.zh_term)
            active_glossary.append(entry)
        elif source_lang == "ja" and entry.ja_term in text:
            glossary_hits.append(entry.ja_term)
            active_glossary.append(entry)

    glossary_text = _build_glossary_prompt(active_glossary)
    system_prompt = _build_system_prompt(source_lang, target_lang, style, glossary_text)

    # データベースのモデルにフォールバック（デフォルト優先、なければ最初のアクティブモデル）
    if model_config is None:
        model_config = (
            db.query(ModelConfig)
            .filter(ModelConfig.is_default == True, ModelConfig.is_active == True)
            .first()
        )
    if model_config is None:
        model_config = (
            db.query(ModelConfig)
            .filter(ModelConfig.is_active == True)
            .first()
        )

    base_url, api_key, model_id, model_name = _get_model_params(model_config)

    start_time = time.time()

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{base_url}/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": model_id,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text},
                ],
                "temperature": 0.3,
                "max_tokens": 4096,
            },
        )
        response.raise_for_status()
        result = response.json()

    elapsed_ms = int((time.time() - start_time) * 1000)
    translated = result["choices"][0]["message"]["content"].strip()

    return translated, model_name, elapsed_ms, glossary_hits
