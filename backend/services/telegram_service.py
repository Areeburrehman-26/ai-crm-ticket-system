"""Telegram Bot API notifications via simple HTTP requests."""
import html
import logging

import requests

from config import settings

logger = logging.getLogger(__name__)


def _is_configured() -> bool:
    return bool(settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_CHAT_ID)


def send_message(text: str) -> bool:
    """Send a Telegram message. Returns False if not configured or on error."""
    if not _is_configured():
        logger.debug("Telegram not configured, skipping notification")
        return False
    url = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": settings.TELEGRAM_CHAT_ID,
        "text": html.escape(text),
        "parse_mode": "HTML",
    }
    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.status_code != 200:
            logger.warning("Telegram API error: %s %s", resp.status_code, resp.text)
            return False
        return True
    except Exception as e:
        logger.warning("Telegram send failed: %s", e)
        return False


def notify_new_ticket(ticket_id: int, title: str, priority: str) -> None:
    send_message(f"New Ticket #{ticket_id}\nTitle: {title}\nPriority: {priority}")


def notify_critical_ticket(ticket_id: int, title: str) -> None:
    send_message(f"CRITICAL Ticket #{ticket_id}\nTitle: {title}")


def notify_ticket_resolved(ticket_id: int, title: str) -> None:
    send_message(f"Ticket Resolved #{ticket_id}\nTitle: {title}")
