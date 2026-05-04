import os
import requests
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")


def send_reservation_notification(dados: dict):
    """Envia notificação de reserva formatada para o Telegram."""
    nome = dados.get("nome", "Não indicado")
    pessoas = dados.get("pessoas", "Não indicado")
    data_hora = dados.get("data_hora", "Não indicado")
    telefone = dados.get("telefone", "Não indicado")

    mensagem = (
        "🍽️ *Nova Reserva — O Casalinho*\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👤 *Nome:* {nome}\n"
        f"👥 *Pessoas:* {pessoas}\n"
        f"📅 *Data \\/Hora:* {data_hora}\n"
        f"📞 *Telefone:* {telefone}\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "⚠️ _Reserva pendente de confirmação_"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": mensagem,
        "parse_mode": "MarkdownV2"
    }

    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()
    return response.json()
