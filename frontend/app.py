from __future__ import annotations

import os

import requests
from reactpy import component, html, hooks, run


BACKEND_URL = os.getenv("BACKEND_URL", "http://127.0.0.1:5000/api/process")


BUTTONS = [
    ("tokenizar", "Tokenizar", "#67b34f"),
    ("normalizar", "Normalización", "#d9b1d7"),
    ("lemmatizar", "Lematización", "#d1ccb8"),
    ("stemming", "Stemming", "#f0e545"),
]


BUTTON_LABELS = {
    "tokenizar": "Tokenizar",
    "normalizar": "Normalización",
    "lemmatizar": "Lematización",
    "stemming": "Stemming",
}


def fetch_analysis(text: str, operation: str) -> dict[str, object]:
    response = requests.post(
        BACKEND_URL,
        json={"text": text, "operation": operation},
        timeout=20,
    )
    response.raise_for_status()
    return response.json()


def summary_block(title: str, items: list[str]) -> object:
  
    return html.div(
        {
            "style": {
                "background_color": "rgba(255, 255, 255, 0.85)",
                "border": "1px solid rgba(39, 60, 90, 0.15)",
                "border_radius": "16px",
                "padding": "14px",
                "box_shadow": "0 10px 24px rgba(19, 33, 54, 0.08)",
            }
        },
        html.h4({"style": {"margin": "0 0 8px", "color": "#19334d"}}, title),
        html.p({"style": {"margin": 0, "line_height": 1.5, "color": "#243746"}}),
    )


@component
def App():
    text, set_text = hooks.use_state(
        " "
    )
    result, set_result = hooks.use_state("")
    detail_title, set_detail_title = hooks.use_state("Salida")
    tokens, set_tokens = hooks.use_state([])
    normalized_tokens, set_normalized_tokens = hooks.use_state([])
    lemmas, set_lemmas = hooks.use_state([])
    stems, set_stems = hooks.use_state([])
    loading, set_loading = hooks.use_state(False)
    error, set_error = hooks.use_state("")

    def process(operation: str):
        def handle_click(event):
            set_loading(True)
            set_error("")
            try:
                data = fetch_analysis(text, operation)
                set_result(str(data.get("display", "")))
                set_detail_title(BUTTON_LABELS.get(operation, operation.title()))
                set_tokens(list(data.get("tokens", [])))
                set_normalized_tokens(list(data.get("normalized_tokens", [])))
                set_lemmas(list(data.get("lemmas", [])))
                set_stems(list(data.get("stems", [])))
            except requests.RequestException as exc:
                set_error(f"No se pudo conectar con el backend: {exc}")
                set_result("")
            except Exception as exc:
                set_error(f"Error inesperado: {exc}")
                set_result("")
            finally:
                set_loading(False)

        return handle_click

    def handle_text_change(event):
        set_text(event["target"]["value"])

    return html.div(
        {
            "style": {
                "min_height": "100vh",
                "padding": "32px 20px",
                "font_family": "Arial, Helvetica, sans-serif",
                "background": "linear-gradient(135deg, #eef4ea 0%, #f6f3ef 45%, #e8f0f7 100%)",
                "color": "#172635",
            }
        },
        html.div(
            {
                "style": {
                    "max_width": "1100px",
                    "margin": "0 auto",
                    "display": "grid",
                    "grid_template_columns": "1.15fr 0.95fr",
                    "gap": "28px",
                    "align_items": "start",
                }
            },
            html.section(
                {
                    "style": {
                        "padding": "28px",
                        "border_radius": "26px",
                        "background": "rgba(255, 255, 255, 0.72)",
                        "backdrop_filter": "blur(8px)",
                        "box_shadow": "0 18px 40px rgba(30, 48, 68, 0.12)",
                        "border": "1px solid rgba(40, 60, 80, 0.12)",
                    }
                },
                html.p({"style": {"margin": "0 0 8px", "font_size": "15px", "font_weight": 700, "color": "#4c5f36"}}, "Fundamentos de Inteligencia Artificial"),
                html.h1({"style": {"margin": "0 0 14px", "font_size": "40px", "line_height": 1.05}}, "Taller PLN"),
                html.p(
                    {
                        "style": {
                            "margin": "0 0 24px",
                            "font_size": "18px",
                            "line_height": 1.6,
                            "color": "#334155",
                        }
                    },
                    " ",
                ),
                html.div(
                    {
                        "style": {
                            "display": "grid",
                            "grid_template_columns": "repeat(2, minmax(0, 1fr))",
                            "gap": "14px",
                            "margin_bottom": "22px",
                        }
                    },
                   
                  
                ),
                html.div(
                    {
                        "style": {
                            "margin_top": "10px",
                            "display": "flex",
                            "gap": "12px",
                            "flex_wrap": "wrap",
                        }
                    },
                    *[
                        html.button(
                            {
                                "on_click": process(operation),
                                "disabled": loading,
                                "style": {
                                    "border": "1px solid rgba(23, 38, 53, 0.18)",
                                    "border_radius": "10px",
                                    "padding": "10px 16px",
                                    "background": color,
                                    "color": "#1d2430",
                                    "font_weight": 700,
                                    "cursor": "pointer",
                                    "box_shadow": "0 6px 18px rgba(20, 32, 48, 0.12)",
                                },
                            },
                            label,
                        )
                        for operation, label, color in BUTTONS
                    ],
                ),
                html.p(
                    {
                        "style": {
                            "margin": "14px 0 0",
                            "min_height": "24px",
                            "font_weight": 700,
                            "color": "#b42318" if error else "#475569",
                        }
                    },
                    error if error else ("Procesando..." if loading else ""),
                ),
            ),
            html.aside(
                {
                    "style": {
                        "padding": "26px",
                        "border_radius": "26px",
                        "background": "linear-gradient(180deg, #c7e3ef 0%, #b7d7e5 100%)",
                        "border": "1px solid rgba(25, 51, 77, 0.18)",
                        "box_shadow": "0 18px 40px rgba(30, 48, 68, 0.10)",
                    }
                },
                html.h2({"style": {"margin": "0 0 16px", "text_align": "center"}}, "Aplicación Básica PLN"),
                html.label({"style": {"display": "block", "font_weight": 700, "margin_bottom": "8px"}}, "Ingresar texto"),
                html.textarea(
                    {
                        "value": text,
                        "on_change": handle_text_change,
                        "rows": 9,
                        "placeholder": "Escribe aquí el texto para analizar...",
                        "style": {
                            "width": "100%",
                            "resize": "vertical",
                            "border_radius": "14px",
                            "border": "1px solid rgba(25, 51, 77, 0.22)",
                            "padding": "14px",
                            "font_size": "16px",
                            "line_height": 1.5,
                            "margin_bottom": "18px",
                            "box_sizing": "border-box",
                        },
                    }
                ),
                html.label({"style": {"display": "block", "font_weight": 700, "margin_bottom": "8px"}}, detail_title),
                html.div(
                    {
                        "style": {
                            "min_height": "220px",
                            "background": "rgba(255, 255, 255, 0.9)",
                            "border_radius": "18px",
                            "border": "1px solid rgba(25, 51, 77, 0.18)",
                            "padding": "16px",
                            "white_space": "pre-wrap",
                            "line_height": 1.6,
                            "box_sizing": "border-box",
                        }
                    },
                    result or " ",
                ),
            ),
        ),
    )


if __name__ == "__main__":
    run(App)