"""Internationalization utilities"""
from bot.i18n.locales import TRANSLATIONS, get_text

class I18nHelper:
    """Helper class for internationalization"""
    
    @staticmethod
    def get_message(key: str, language: str = "uz", **kwargs) -> str:
        """Get translated message with variable substitution"""
        message = get_text(key, language)
        if kwargs:
            try:
                message = message.format(**kwargs)
            except KeyError:
                pass
        return message
    
    @staticmethod
    def get_supported_languages() -> list:
        """Get list of supported languages"""
        return list(TRANSLATIONS.keys())
