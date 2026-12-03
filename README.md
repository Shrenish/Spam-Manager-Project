# SMP (Spam Manager Project)

**SMP (Spam Manager Project)** is a hybrid spam detection system that combines **fuzzy SHA-1 signature matching** with a **Multinomial Naive Bayes** machine learning classifier (`CountVectorizer` + `MultinomialNB`) and a local SQLite signature store with automatic signature learning.

## Features
- **Fuzzy Signature Digesting (`smp_digest.py`)**: Normalizes text and RFC822 emails by stripping volatile URLs, email addresses, and extra whitespace to compute a SHA-1 signature (`SMPDigester`) that catches both exact and mutated spam variants.
- **ML Classification (`smp_engine.py`)**: Uses `CountVectorizer` and `MultinomialNB` (`SMPDetector`) to score unseen messages and surface top contributing tokens via Naive Bayes log-odds.
- **Hybrid Fusion & Auto-Learning**: Combines signature confidence with ML probability and automatically registers high-confidence spam detections (`>= 0.90`) into the local SQLite signature store (`smp_signatures.db`).
- **CLI Interface (`smp_cli.py`)**: Check messages/files, report spam, whitelist legitimate messages, inspect store stats, or run the built-in demo.
- **Notebook (`SMP_Spam_Identifier.ipynb`)**: Interactive Multinomial Naive Bayes training and evaluation notebook.

## Quick Start

```powershell
# Run the built-in hybrid detection demo
.\.venv\Scripts\python.exe smp_cli.py demo

# Check a message
.\.venv\Scripts\python.exe smp_cli.py check "Congratulations! You've won a free prize."

# Report spam or whitelist a legitimate message
.\.venv\Scripts\python.exe smp_cli.py report "Known spam message"
.\.venv\Scripts\python.exe smp_cli.py whitelist "Legitimate message"

# View signature store statistics
.\.venv\Scripts\python.exe smp_cli.py stats
```

## Author
**Shrenish**
