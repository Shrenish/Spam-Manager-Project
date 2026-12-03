"""
CLI for SMP (Spam Manager Project).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from smp_engine import SMPDetector


def print_result(label: str, res) -> None:
    print(f"\n=== {label} ===")
    print(f"Verdict            : {res.verdict}")
    print(f"SMP Hybrid Score   : {res.smp_score:.4f}")
    print(f"ML Spam Prob       : {res.ml_spam_probability:.4f}")
    print(f"SMP Digest         : {res.signature_digest}")
    print(f"Signature Counts   : reports={res.signature_reports}, whitelists={res.signature_whitelists} (score={res.signature_score:.4f})")
    print(f"Auto-Learned       : {res.auto_learned}")
    if res.top_spam_tokens:
        tokens_str = ", ".join(f"{tok}({score:+.2f})" for tok, score in res.top_spam_tokens)
        print(f"Top Tokens (log-odds): {tokens_str}")


def run_demo(detector: SMPDetector) -> None:
    print("Running SMP (Spam Manager Project) Demo...")
    samples = [
        ("Legitimate Message", "Hey, are we still meeting for lunch at 1pm today?"),
        ("New Spam (ML + Auto-Learn)", "Congratulations, you've won a free Sony camera! Click here to claim your prize now."),
        ("Mutated Spam Variant (Caught by SMP Fuzzy Digest!)", "Congratulations, you've won a free Sony camera! Click here to claim your prize now. http://evil-tracker.example/123"),
    ]
    for title, text in samples:
        res = detector.analyze(text)
        print_result(title, res)

    print("\n--- SMP Signature Store Stats ---")
    print(detector.store.stats())


def main() -> int:
    parser = argparse.ArgumentParser(description="SMP (Spam Manager Project) CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Analyze a message or file")
    p_check.add_argument("text", nargs="?", help="Message text to check")
    p_check.add_argument("--file", type=Path, help="Path to text/email file")

    p_report = sub.add_parser("report", help="Report a message as spam to SMP store")
    p_report.add_argument("text", help="Spam message text")

    p_white = sub.add_parser("whitelist", help="Whitelist a legitimate message")
    p_white.add_argument("text", help="Ham message text")

    sub.add_parser("stats", help="Show local SMP signature store statistics")
    sub.add_parser("demo", help="Run a demonstration of SMP hybrid detection")

    args = parser.parse_args()
    detector = SMPDetector()
    detector.train_default()

    if args.command == "check":
        if args.file:
            content = args.file.read_text(encoding="utf-8", errors="ignore")
        elif args.text:
            content = args.text
        else:
            print("Error: provide either message text or --file", file=sys.stderr)
            return 1
        res = detector.analyze(content)
        print_result("SMP Analysis Result", res)
    elif args.command == "report":
        digest, rep, wl = detector.report_spam(args.text)
        print(f"Reported spam digest {digest} -> reports={rep}, whitelists={wl}")
    elif args.command == "whitelist":
        digest, rep, wl = detector.whitelist_ham(args.text)
        print(f"Whitelisted digest {digest} -> reports={rep}, whitelists={wl}")
    elif args.command == "stats":
        print("SMP Signature Store Stats:", detector.store.stats())
    elif args.command == "demo":
        run_demo(detector)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
