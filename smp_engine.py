"""
SMP (Spam Manager Project) - Hybrid Spam Detection Engine
---------------------------------------------------------
Combines fuzzy SHA-1 message signature digesting with a Multinomial Naive Bayes
ML classifier (`CountVectorizer` + `MultinomialNB`) and a local SQLite signature
store with automatic signature learning.
"""

from __future__ import annotations

import email
import math
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

from smp_digest import SMPDigester


# Curated starter dataset so SMP works out-of-the-box
DEFAULT_TRAINING_DATA: list[tuple[int, str]] = [
    # Spam (1)
    (1, "Congratulations, you've won a free Sony camera! Click here to claim now."),
    (1, "URGENT! Your bank account has been compromised. Verify your password immediately at http://bit.ly/fake"),
    (1, "FREE entry in 2 a wkly comp to win FA Cup final tkts 21st May 2005. Text FA to 87121"),
    (1, "You have been selected for a $1000 Walmart gift card. Reply WIN to claim your prize!"),
    (1, "Claim your free ringtone now! Call 09061701461 to receive your reward. T&C apply."),
    (1, "WINNER!! As a valued network customer you have been selected to receive a £900 prize reward!"),
    (1, "Act now! Limited time offer: 90% discount on luxury watches. Buy today!"),
    (1, "Get rich quick! Work from home and earn $5000 a week. No experience needed."),
    (1, "Your parcel is waiting for delivery. Pay £1.99 customs fee at http://spam-delivery.example"),
    (1, "Hot singles in your area want to meet you tonight! Click to chat free."),
    (1, "Loan approved! Get $10,000 cash today with zero credit check. Apply now."),
    (1, "Txt STOP to 89693 to unsubscribe from this weekly prize draw. £1.50/msg."),
    # Ham (0)
    (0, "Hi, I'm glad to share the program that I've written with everyone."),
    (0, "Hey, are we still meeting for lunch at 1pm today?"),
    (0, "Can you please send me the updated project report before the 3pm meeting?"),
    (0, "Happy birthday! Hope you have a wonderful day with family and friends."),
    (0, "I'll be home in 20 minutes, do we need anything from the grocery store?"),
    (0, "Thanks for your help yesterday, the presentation went really well."),
    (0, "Let me know when you're free to review the pull request for the backend."),
    (0, "The train was delayed by 10 minutes, I will call you once I arrive at the station."),
    (0, "Did you finish reading the machine learning paper we discussed in class?"),
    (0, "Good morning! Just checking in to see how the deployment is going."),
    (0, "Please find attached the invoice for last month's consulting services."),
    (0, "See you tomorrow morning at the office. Don't forget your laptop!"),
]


@dataclass
class SMPAnalysisResult:
    """Structured result from the SMP (Spam Manager Project) Engine."""

    verdict: str  # "SPAM", "SUSPICIOUS", or "HAM"
    smp_score: float  # 0.0 to 1.0
    signature_digest: str
    signature_reports: int
    signature_whitelists: int
    signature_score: float
    ml_spam_probability: float
    auto_learned: bool = False
    top_spam_tokens: list[tuple[str, float]] = field(default_factory=list)


class SMPSignatureStore:
    """SQLite-backed local signature store for SMP fuzzy digest counts."""

    def __init__(self, db_path: str | Path = "smp_signatures.db") -> None:
        self.db_path = str(db_path)
        self._init_db()

    def _init_db(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS digests (
                    digest TEXT PRIMARY KEY,
                    report_count INTEGER NOT NULL DEFAULT 0,
                    whitelist_count INTEGER NOT NULL DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()

    def check(self, digest: str) -> tuple[int, int]:
        """Return (report_count, whitelist_count) for a signature digest."""
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT report_count, whitelist_count FROM digests WHERE digest = ?",
                (digest,),
            ).fetchone()
            return (row[0], row[1]) if row else (0, 0)

    def report(self, digest: str, increment: int = 1) -> tuple[int, int]:
        """Increment spam report count for a digest."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO digests (digest, report_count, whitelist_count)
                VALUES (?, ?, 0)
                ON CONFLICT(digest) DO UPDATE SET
                    report_count = report_count + ?,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (digest, increment, increment),
            )
            conn.commit()
        return self.check(digest)

    def whitelist(self, digest: str, increment: int = 1) -> tuple[int, int]:
        """Increment whitelist count for a digest."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO digests (digest, report_count, whitelist_count)
                VALUES (?, 0, ?)
                ON CONFLICT(digest) DO UPDATE SET
                    whitelist_count = whitelist_count + ?,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (digest, increment, increment),
            )
            conn.commit()
        return self.check(digest)

    def stats(self) -> dict[str, int]:
        """Return summary statistics of stored SMP signatures."""
        with sqlite3.connect(self.db_path) as conn:
            total, reports, whitelists = conn.execute(
                "SELECT COUNT(*), COALESCE(SUM(report_count), 0), COALESCE(SUM(whitelist_count), 0) FROM digests"
            ).fetchone()
            return {
                "unique_digests": total,
                "total_reports": reports,
                "total_whitelists": whitelists,
            }


class SMPDetector:
    """
    SMP (Spam Manager Project) Hybrid Detector.

    - Fuzzy SHA-1 signature matching catches exact and mutated spam.
    - MultinomialNB catches novel spam based on token probabilities.
    - High-confidence ML spam detections are automatically digested into the
      SMP signature store (auto-learning) so future variants are caught immediately.
    """

    def __init__(
        self,
        db_path: str | Path = "smp_signatures.db",
        auto_learn_threshold: float = 0.90,
        signature_weight: float = 0.45,
        ml_weight: float = 0.55,
    ) -> None:
        self.store = SMPSignatureStore(db_path=db_path)
        self.auto_learn_threshold = auto_learn_threshold
        self.signature_weight = signature_weight
        self.ml_weight = ml_weight
        self.vectorizer = CountVectorizer(stop_words="english")
        self.classifier = MultinomialNB()
        self._is_trained = False

    @staticmethod
    def compute_digest(text: str) -> str:
        """Compute a fuzzy SHA-1 digest for raw text or an RFC822 email."""
        return SMPDigester(text).value

    def train(self, messages: Iterable[str], labels: Iterable[int]) -> None:
        """Train the Multinomial Naive Bayes model on (messages, labels)."""
        msg_list = list(messages)
        label_list = list(labels)
        X = self.vectorizer.fit_transform(msg_list)
        self.classifier.fit(X, label_list)
        self._is_trained = True

    def train_default(self) -> None:
        """Train on SMSSpamCollection if present, otherwise on DEFAULT_TRAINING_DATA."""
        sms_path = Path("SMSSpamCollection")
        if sms_path.exists():
            labels, messages = [], []
            with sms_path.open("r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    parts = line.rstrip("\n").split("\t", 1)
                    if len(parts) == 2:
                        lbl, msg = parts
                        labels.append(1 if lbl.strip().lower() == "spam" else 0)
                        messages.append(msg)
            if messages:
                self.train(messages, labels)
                return

        labels = [lbl for lbl, _ in DEFAULT_TRAINING_DATA]
        messages = [msg for _, msg in DEFAULT_TRAINING_DATA]
        self.train(messages, labels)

    def _signature_confidence(self, reports: int, whitelists: int) -> float:
        """Convert report/whitelist counts into a [0.0, 1.0] spam score."""
        if reports == 0 and whitelists == 0:
            return 0.5
        net = reports - (2 * whitelists)
        return 1.0 / (1.0 + math.exp(-0.8 * net))

    def _top_tokens(self, text: str, limit: int = 5) -> list[tuple[str, float]]:
        """Return top tokens in `text` ranked by Naive Bayes spam log-odds."""
        if not self._is_trained:
            return []
        analyzer = self.vectorizer.build_analyzer()
        tokens = set(analyzer(text))
        vocab = self.vectorizer.vocabulary_
        log_prob = self.classifier.feature_log_prob_
        scored: list[tuple[str, float]] = []
        for tok in tokens:
            if tok in vocab:
                idx = vocab[tok]
                log_odds = float(log_prob[1, idx] - log_prob[0, idx])
                scored.append((tok, round(log_odds, 3)))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:limit]

    def analyze(self, text: str, auto_learn: bool = True) -> SMPAnalysisResult:
        """Analyze a message using both SMP fuzzy signatures and MultinomialNB."""
        if not self._is_trained:
            self.train_default()

        digest = self.compute_digest(text)
        reports, whitelists = self.store.check(digest)
        sig_score = self._signature_confidence(reports, whitelists)

        X = self.vectorizer.transform([text])
        ml_prob = float(self.classifier.predict_proba(X)[0][1])

        if reports == 0 and whitelists == 0:
            smp_score = ml_prob
        else:
            smp_score = (self.signature_weight * sig_score) + (self.ml_weight * ml_prob)

        auto_learned = False
        if auto_learn and ml_prob >= self.auto_learn_threshold and reports == 0:
            reports, whitelists = self.store.report(digest)
            sig_score = self._signature_confidence(reports, whitelists)
            auto_learned = True

        if smp_score >= 0.65:
            verdict = "SPAM"
        elif smp_score >= 0.40:
            verdict = "SUSPICIOUS"
        else:
            verdict = "HAM"

        return SMPAnalysisResult(
            verdict=verdict,
            smp_score=round(smp_score, 4),
            signature_digest=digest,
            signature_reports=reports,
            signature_whitelists=whitelists,
            signature_score=round(sig_score, 4),
            ml_spam_probability=round(ml_prob, 4),
            auto_learned=auto_learned,
            top_spam_tokens=self._top_tokens(text),
        )

    def report_spam(self, text: str) -> tuple[str, int, int]:
        """Manually report a message as spam to the SMP signature store."""
        digest = self.compute_digest(text)
        reports, whitelists = self.store.report(digest)
        return digest, reports, whitelists

    def whitelist_ham(self, text: str) -> tuple[str, int, int]:
        """Manually whitelist a message in the SMP signature store."""
        digest = self.compute_digest(text)
        reports, whitelists = self.store.whitelist(digest)
        return digest, reports, whitelists
