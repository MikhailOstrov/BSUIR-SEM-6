"""Bootstrap script: downloads all NLTK corpora and the spaCy model needed
by the EYAZIIS labs. Run once after `pip install -r requirements.txt`."""
import subprocess
import sys

import nltk

NLTK_PACKAGES = [
    "punkt",
    "punkt_tab",
    "averaged_perceptron_tagger_eng",
    "wordnet",
    "stopwords",
    "omw-1.4",
    "words",
]

SPACY_MODEL = "en_core_web_sm"


def main() -> None:
    print("Downloading NLTK corpora...")
    for pkg in NLTK_PACKAGES:
        print(f"  - {pkg}")
        nltk.download(pkg, quiet=True)
    print("NLTK done.")

    print(f"Ensuring spaCy model '{SPACY_MODEL}' is installed...")
    try:
        import spacy

        spacy.load(SPACY_MODEL)
        print("spaCy model already present.")
    except Exception:
        subprocess.check_call([sys.executable, "-m", "spacy", "download", SPACY_MODEL])
        print("spaCy model installed.")

    print("All resources ready.")


if __name__ == "__main__":
    main()
