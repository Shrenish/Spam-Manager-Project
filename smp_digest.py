"""
SMP (Spam Manager Project) - Fuzzy Signature Digester
-----------------------------------------------------
Normalizes email/SMS payloads by stripping volatile elements (URLs, email
addresses, extra whitespace, and punctuation noise) and computes a SHA-1
fuzzy digest for spam signature matching.
"""

from __future__ import annotations

import email
import hashlib
import re
from email.message import Message


_URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
_EMAIL_RE = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")
_WHITESPACE_RE = re.compile(r"\s+")


class SMPDigester:
    """Computes a normalized fuzzy SHA-1 signature for text or RFC822 messages."""

    def __init__(self, message: Message | str) -> None:
        if isinstance(message, str):
            parsed = email.message_from_string(message)
            if not parsed.keys():
                parsed = email.message_from_string(f"Content-Type: text/plain\n\n{message}")
            self.message = parsed
        else:
            self.message = message
        self.value = self._compute()

    def _extract_text(self) -> str:
        parts: list[str] = []
        if self.message.is_multipart():
            for part in self.message.walk():
                if part.get_content_type() in ("text/plain", "text/html"):
                    payload = part.get_payload(decode=True)
                    if isinstance(payload, bytes):
                        parts.append(payload.decode("utf-8", errors="ignore"))
                    elif isinstance(payload, str):
                        parts.append(payload)
        else:
            payload = self.message.get_payload(decode=True)
            if isinstance(payload, bytes):
                parts.append(payload.decode("utf-8", errors="ignore"))
            elif isinstance(payload, str):
                parts.append(payload)
            else:
                parts.append(str(self.message.get_payload() or ""))
        return "\n".join(parts)

    @staticmethod
    def normalize(text: str) -> str:
        """Strip volatile URLs, email addresses, and normalize whitespace."""
        cleaned = _URL_RE.sub("", text)
        cleaned = _EMAIL_RE.sub("", cleaned)
        cleaned = _WHITESPACE_RE.sub(" ", cleaned).strip().lower()
        return cleaned

    def _compute(self) -> str:
        raw_text = self._extract_text()
        normalized = self.normalize(raw_text)
        return hashlib.sha1(normalized.encode("utf-8")).hexdigest()
