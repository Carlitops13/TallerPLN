from __future__ import annotations

import re
import unicodedata

from flask import Flask, jsonify, request
from flask_cors import CORS
import spacy
from nltk.stem.snowball import SnowballStemmer


app = Flask(__name__)
CORS(app)

# Cargar modelo de spaCy para español
try:
    nlp = spacy.load("es_core_news_sm")
except OSError:
    print("Modelo 'es_core_news_sm' no encontrado. Instálalo con:")
    print("python -m spacy download es_core_news_sm")
    nlp = None

# Inicializar stemmer para español
stemmer = SnowballStemmer("spanish")


def strip_accents(text: str) -> str:
    normalized = unicodedata.normalize("NFD", text)
    return "".join(character for character in normalized if unicodedata.category(character) != "Mn")


def tokenize(text: str) -> list[str]:
    """Tokenizar con spaCy."""
    if not nlp:
        return re.findall(r"[\wáéíóúüñÁÉÍÓÚÜÑ]+", text.lower(), flags=re.UNICODE)
    doc = nlp(text)
    return [token.text.lower() for token in doc]


def normalize_token(token: str) -> str:
    """Normalizar: sin acentos y minúsculas."""
    return strip_accents(token.lower())


def normalize_text(text: str) -> str:
    """Normalizar texto: sin acentos, minúsculas, sin puntuación."""
    cleaned = strip_accents(text.lower())
    cleaned = re.sub(r"[^a-z0-9ñ\s]", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def lemmatize_token(token: str) -> str:
    """Lematizar con spaCy."""
    if not nlp:
        return token
    doc = nlp(token)
    if len(doc) > 0 and doc[0].lemma_:
        return doc[0].lemma_
    return token


def stem_token(token: str) -> str:
    """Extraer raíz (stemming) con NLTK SnowballStemmer para español."""
    normalized = normalize_token(token)
    return stemmer.stem(normalized)


def analyze_text(text: str) -> dict[str, object]:
    """Analizar texto completo: tokenización, normalización, lematización, stemming."""
    tokens = tokenize(text)
    normalized_tokens = [normalize_token(token) for token in tokens]
    lemmas = [lemmatize_token(token) for token in tokens]
    stems = [stem_token(token) for token in tokens]
    normalized_text_value = normalize_text(text)

    return {
        "original_text": text,
        "tokens": tokens,
        "normalized_text": normalized_text_value,
        "normalized_tokens": normalized_tokens,
        "lemmas": lemmas,
        "stems": stems,
    }


def format_stage_result(operation: str, analysis: dict[str, object]) -> str:
    """Formatear resultado según la operación solicitada."""
    if operation == "tokenizar":
        tokens = analysis["tokens"]
        return ", ".join(tokens) if tokens else "No se encontraron tokens."

    if operation == "normalizar":
        normalized_text = analysis["normalized_text"]
        return normalized_text if normalized_text else "No se obtuvo texto normalizado."

    if operation == "lemmatizar":
        lemmas = analysis["lemmas"]
        return ", ".join(lemmas) if lemmas else "No se pudieron generar lemas."

    if operation == "stemming":
        stems = analysis["stems"]
        return ", ".join(stems) if stems else "No se pudieron generar raíces."

    return ""


@app.get("/api/health")
def health() -> tuple[dict[str, str], int]:
    """Health check endpoint."""
    return {"status": "ok"}, 200


@app.post("/api/process")
def process_text() -> tuple[dict[str, object], int]:
    """Procesar texto con PLN."""
    if not nlp:
        return {
            "error": "Modelo spaCy no disponible. Instala el modelo: python -m spacy download es_core_news_sm"
        }, 503

    payload = request.get_json(silent=True) or {}
    text = str(payload.get("text", "")).strip()
    operation = str(payload.get("operation", "all")).strip().lower()

    if not text:
        return {"error": "Debes ingresar un texto para procesar."}, 400

    analysis = analyze_text(text)
    response = {
        **analysis,
        "operation": operation,
        "display": format_stage_result(operation, analysis),
    }

    return response, 200


if __name__ == "__main__":
    if not nlp:
        print("ERROR: Instala el modelo spaCy antes de ejecutar:")
        print("python -m spacy download es_core_news_sm")
    else:
        print("spaCy modelo 'es_core_news_sm' cargado correctamente.")
        app.run(host="0.0.0.0", port=5000, debug=True)