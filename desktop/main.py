from pathlib import Path
import sys
import webview

ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
HTML = ROOT / "web" / "index.html"
if not HTML.exists():
    HTML = ROOT / "index.html"

if __name__ == "__main__":
    if not HTML.exists():
        raise SystemExit(f"UI not found: {HTML}")
    webview.create_window(
        "STM32L152RE Configurator",
        HTML.as_uri(),
        width=1500,
        height=950,
        min_size=(1050, 700),
        background_color="#101827",
    )
    webview.start()
