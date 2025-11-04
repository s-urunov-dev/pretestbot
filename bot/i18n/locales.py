"""Multilingual locales configuration"""

TRANSLATIONS = {
    "en": {
        # Common
        "welcome": "Welcome",
        "error": "Error",
        "success": "Success",
        "loading": "Loading...",
        
        # Auth
        "login": "Login",
        "logout": "Logout",
        "invalid_credentials": "Invalid credentials",
        "token_expired": "Token expired",
        
        # Tickets
        "new_ticket": "New Ticket",
        "ticket_created": "Ticket created successfully",
        "ticket_closed": "Ticket closed",
        "support": "Support",
        
        # Operators
        "available": "Available",
        "busy": "Busy",
        "offline": "Offline",
        
        # Payment
        "payment": "Payment",
        "balance": "Balance",
        "transaction": "Transaction",
        "amount": "Amount",
    },
    "uz": {
        # Common
        "welcome": "Xush kelibsiz",
        "error": "Xato",
        "success": "Muvaffaqiyatli",
        "loading": "Yuklanmoqda...",
        
        # Auth
        "login": "Kirish",
        "logout": "Chiqish",
        "invalid_credentials": "Noto'g'ri credentials",
        "token_expired": "Token muddati tugadi",
        
        # Tickets
        "new_ticket": "Yangi Tiket",
        "ticket_created": "Tiket muvaffaqiyatli yaratildi",
        "ticket_closed": "Tiket yopildi",
        "support": "Qo'llab-quvvatlash",
        
        # Operators
        "available": "Mavjud",
        "busy": "Band",
        "offline": "Oflayn",
        
        # Payment
        "payment": "To'lov",
        "balance": "Balans",
        "transaction": "Tranzaksiya",
        "amount": "Summa",
    },
    "ru": {
        # Common
        "welcome": "Добро пожаловать",
        "error": "Ошибка",
        "success": "Успешно",
        "loading": "Загрузка...",
        
        # Auth
        "login": "Вход",
        "logout": "Выход",
        "invalid_credentials": "Неверные учетные данные",
        "token_expired": "Токен истек",
        
        # Tickets
        "new_ticket": "Новый тикет",
        "ticket_created": "Тикет успешно создан",
        "ticket_closed": "Тикет закрыт",
        "support": "Поддержка",
        
        # Operators
        "available": "Доступен",
        "busy": "Занят",
        "offline": "Оффлайн",
        
        # Payment
        "payment": "Платеж",
        "balance": "Баланс",
        "transaction": "Транзакция",
        "amount": "Сумма",
    }
}

def get_text(key: str, language: str = "uz") -> str:
    """Get translated text"""
    if language not in TRANSLATIONS:
        language = "uz"
    return TRANSLATIONS[language].get(key, key)
