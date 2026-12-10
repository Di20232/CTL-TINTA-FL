import os

import reflex as rx

# No Render o endereco publico vem pronto em RENDER_EXTERNAL_URL (no build e na
# execucao). Telas e servidor ficam no mesmo endereco.
URL_PUBLICA = os.environ.get("RENDER_EXTERNAL_URL", "").strip().rstrip("/")

extras = {}
if URL_PUBLICA:
    extras = {"api_url": URL_PUBLICA, "deploy_url": URL_PUBLICA, "cors_allowed_origins": [URL_PUBLICA]}

config = rx.Config(
    app_name="app_reflex",
    # o selo do Reflex no canto de baixo cobria o botao "Mais" no celular
    show_built_with_reflex=False,
    plugins=[
        rx.plugins.SitemapPlugin(),
        rx.plugins.TailwindV4Plugin(),
        rx.plugins.RadixThemesPlugin(theme=rx.theme(appearance="light", accent_color="blue")),
    ],
    **extras,
)
