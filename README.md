# Spam Manager Project (SMP)

SMP is a command-line spam analysis prototype that combines a text classifier with a local, user-feedback-driven signature store.

## How it works

The detector combines two signals:

1. **Message classification:** A `CountVectorizer` transforms message text into token counts, and a `MultinomialNB` classifier estimates the spam probability.
2. **Normalized message signatures:** `SMPDigester` extracts message text, removes URLs and email addresses, normalizes whitespace and case, and computes a SHA-1 digest. Reports and whitelist actions update the corresponding SQLite record.

When a signature has prior reports or whitelist feedback, the engine combines the signature score and classifier probability. It returns one of three verdicts: `SPAM`, `SUSPICIOUS`, or `HAM`.

> The signature mechanism is normalization-based matching. It is not a general edit-distance or semantic similarity system.

## Features

- Analyze a message or text file from the command line.
- Train from a local `SMSSpamCollection` file when present; otherwise use the small curated starter sample in the source.
- Report a message as spam or whitelist it as legitimate.
- Persist signature feedback in SQLite.
- Automatically add qualifying high-confidence detections to the signature store.
- Display the model probability, signature counts, hybrid score, and contributing spam tokens.
- Run a built-in demonstration.

## Technology

- Python 3
- scikit-learn
- `CountVectorizer`
- `MultinomialNB`
- SQLite
- Python standard library

## Repository layout

```text
.
├── smp_cli.py                  # CLI commands
├── smp_engine.py               # Classifier, signature store, and hybrid decision
├── smp_digest.py               # Email/text normalization and digest generation
├── smp_signatures.db           # SQLite signature database
├── SMP_Spam_Identifier.ipynb   # Separate model exploration notebook
└── SMP/                        # Packaging and legacy project files
```

## Getting started

### Prerequisites

- Python 3.10+
- pip

### Install

```bash
git clone https://github.com/Shrenish/Spam-Manager-Project.git
cd Spam-Manager-Project
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Install the CLI dependency:

```bash
python -m pip install scikit-learn
```

### Commands

```bash
# Run the built-in demonstration
python smp_cli.py demo

# Analyze a message
python smp_cli.py check "Congratulations! You won a prize."

# Analyze a text file
python smp_cli.py check --file message.txt

# Record spam or whitelist feedback
python smp_cli.py report "Known spam message"
python smp_cli.py whitelist "Legitimate message"

# Inspect local signature-store statistics
python smp_cli.py stats
```

The SQLite database is created or updated at the configured database path (by default, `smp_signatures.db` in the working directory).

## Important implementation notes

- The bundled starter training sample is intentionally small; it demonstrates the pipeline and is not a production-grade training dataset.
- If you provide `SMSSpamCollection` in the working directory, the current training routine uses it instead of the starter sample.
- A whitelist record changes the signature score; it does not remove a message from the classifier's learned vocabulary.
- SHA-1 is used here as a deterministic content digest, not as a security or authentication mechanism.

## Testing

No dedicated automated test suite is currently present in the repository. Use the CLI demo and sample commands to exercise the main workflow.
