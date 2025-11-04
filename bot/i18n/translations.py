TRANSLATIONS = {
    "en": {
        "start_welcome": "👋 Welcome to PreTest Bot!",
        "start_message": "I'm here to help you prepare for your test. Choose an option:",
        "register_button": "📝 Register",
        "something_button": "✨ Something",
        "support_button": "🛠 Support",
        "language_button": "🌐 Language",
        "back_button": "⬅️ Back",
        "select_language": "🌐 Select your language:",
        "language_changed": "✅ Language changed to English",
        "support_text": "📞 Support Contact:\nEmail: support@pretest.com\nTelegram: @pretest_support",
        "something_text": "✨ This feature is coming soon!",
        "register_name": "📝 Please enter your full name:",
        "register_phone": "📱 Please enter your phone number:",
        "register_source": "📌 How did you hear about us?",
        "register_success": "✅ Registration successful! Welcome aboard!",
        "register_error": "❌ Registration failed. Please try again.",
        "main_menu": "📋 Main Menu",
    },
    "uz": {
        "start_welcome": "👋 PreTest Bot'ga xush kelibsiz!",
        "start_message": "Men sizga test uchun tayyorlanishda yordam beraman. Variantni tanlang:",
        "register_button": "📝 Ro'yxatdan o'tish",
        "something_button": "✨ Boshqa",
        "support_button": "🛠 Qo'llab-quvvatlash",
        "language_button": "🌐 Til",
        "back_button": "⬅️ Orqaga",
        "select_language": "🌐 Tilni tanlang:",
        "language_changed": "✅ Til o'zbekchaga o'zgartirildi",
        "support_text": "📞 Qo'llab-quvvatlash:\nEmail: support@pretest.com\nTelegram: @pretest_support",
        "something_text": "✨ Bu xususiyat tez orada keladi!",
        "register_name": "📝 Iltimos, to'liq ismingizni kiriting:",
        "register_phone": "📱 Iltimos, telefon raqamingizni kiriting:",
        "register_source": "📌 Biz haqida qayerdan bilib oldingiz?",
        "register_success": "✅ Ro'yxatdan o'tish muvaffaqiyatli! Xush kelibsiz!",
        "register_error": "❌ Ro'yxatdan o'tish muvaffaqiyat bo'lmadi. Qayta urinib ko'ring.",
        "main_menu": "📋 Asosiy menyu",
    },
    "ru": {
        "start_welcome": "👋 Добро пожаловать в PreTest Bot!",
        "start_message": "Я здесь, чтобы помочь вам подготовиться к тесту. Выберите опцию:",
        "register_button": "📝 Регистрация",
        "something_button": "✨ Что-то",
        "support_button": "🛠 Поддержка",
        "language_button": "🌐 Язык",
        "back_button": "⬅️ Назад",
        "select_language": "🌐 Выберите язык:",
        "language_changed": "✅ Язык изменен на русский",
        "support_text": "📞 Контакт поддержки:\nEmail: support@pretest.com\nTelegram: @pretest_support",
        "something_text": "✨ Эта функция скоро появится!",
        "register_name": "📝 Пожалуйста, введите ваше полное имя:",
        "register_phone": "📱 Пожалуйста, введите ваш номер телефона:",
        "register_source": "📌 Как вы о нас узнали?",
        "register_success": "✅ Регистрация успешна! Добро пожаловать!",
        "register_error": "❌ Регистрация не удалась. Пожалуйста, попробуйте еще раз.",
        "main_menu": "📋 Главное меню",
    }
}


def get_text(language: str, key: str) -> str:
    """Get translated text by language and key"""
    if language not in TRANSLATIONS:
        language = "en"
    return TRANSLATIONS[language].get(key, f"[{key}]")
