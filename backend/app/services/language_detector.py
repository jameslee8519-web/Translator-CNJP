import re


def detect_language(text: str) -> str:
    """
    テキストの言語を判定する。
    ひらがな・カタカナが存在すれば日本語、CJK文字のみなら中国語と判断する。
    """
    if not text or not text.strip():
        return "unknown"

    # ひらがな・カタカナは日本語固有の文字
    hiragana_count = len(re.findall(r"[\u3040-\u309F]", text))
    katakana_count = len(re.findall(r"[\u30A0-\u30FF]", text))
    kanji_count = len(re.findall(r"[\u4E00-\u9FFF]", text))

    japanese_kana = hiragana_count + katakana_count

    if japanese_kana > 0:
        return "ja"

    if kanji_count > 0:
        return "zh"

    return "unknown"


def get_translation_direction(text: str, requested_direction: str) -> tuple[str, str]:
    """
    翻訳方向を決定し、(source_lang, target_lang) のタプルを返す。
    requested_directionが"auto"の場合は言語を自動検出する。
    """
    if requested_direction == "zh2ja":
        return "zh", "ja"
    elif requested_direction == "ja2zh":
        return "ja", "zh"
    else:
        # 自動検出
        detected = detect_language(text)
        if detected == "ja":
            return "ja", "zh"
        else:
            # 不明な場合はデフォルトで中国語→日本語
            return "zh", "ja"
