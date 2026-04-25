"""
notifier.py
-----------
Displays Windows toast / balloon notifications using the plyer library.
Falls back to a simple print statement if plyer is unavailable.
"""

import logging
import sys

logger = logging.getLogger(__name__)


def notify(title: str, message: str) -> None:
    """Send a desktop notification (Windows balloon / toast)."""
    # Use sys.stdout with utf-8 encoding to safely handle all characters
    print(f"\n[NOTIFY] [{title}]\n    {message}\n",
          file=open(sys.stdout.fileno(), mode='w', encoding='utf-8', closefd=False))
    try:
        from plyer import notification  # type: ignore

        notification.notify(
            title=title,
            message=message,
            app_name="Smart Search Assistant",
            timeout=8,  # seconds the notification stays visible
        )
        logger.info("Desktop notification sent: %s", title)
    except Exception as exc:  # noqa: BLE001
        logger.debug("Desktop notification unavailable: %s", exc)
