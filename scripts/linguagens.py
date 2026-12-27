"""Gera um SVG com as linguagens dos repositórios públicos de um usuário.

Uso: python scripts/linguagens.py <usuario> <saida.svg>
Usa GITHUB_TOKEN, se existir, para ter um limite maior de requisições.
"""
import json
import os
import sys
import urllib.request
from collections import Counter
from html import escape
from pathlib import Path

INK, PAPER = "#14203A", "#F6F1E4"
CORES = ["#FF5A36", "#8ECBF2", "#3DBE7B", "#FFC53D", "#A78BDB"]
OUTRAS = "#7C879E"
FONTE = "Bahnschrift, 'DIN Alternate', 'Segoe UI', Helvetica, Arial, sans-serif"


def api(url):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "readme-linguagens"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
        return json.load(r)


def coletar(usuario):
    total, pagina = Counter(), 1
    while repos := api(f"https://api.github.com/users/{usuario}/repos?per_page=100&page={pagina}"):
        for repo in repos:
            if not repo["fork"]:
                total.update(api(repo["languages_url"]))
        pagina += 1
    return total


def desenhar(total):
    soma = sum(total.values())
    if not soma:
        raise SystemExit("Nenhuma linguagem encontrada.")
    itens = [(n, v / soma, CORES[i]) for i, (n, v) in enumerate(total.most_common(len(CORES)))]
    resto = 1 - sum(p for _, p, _ in itens)
    if resto > 0.0005:
        itens.append(("Outras", resto, OUTRAS))

    barra, legenda, x = [], [], 60.0
    for i, (nome, parte, cor) in enumerate(itens):
        largura = parte * 1080
        barra.append(f'<rect x="{x:.1f}" y="52" width="{largura:.1f}" height="44" fill="{cor}"/>')
        x += largura
        cx, cy = 60 + (i % 3) * 370, 162 + (i // 3) * 60
        pct = f"{parte * 100:.1f}".replace(".", ",")
        legenda.append(
            f'<rect x="{cx}" y="{cy - 23}" width="24" height="24" rx="5" fill="{cor}"/>'
            f'<text x="{cx + 38}" y="{cy}" fill="{PAPER}">{escape(nome)} '
            f'<tspan fill="{PAPER}" fill-opacity=".7">{pct}%</tspan></text>'
        )
    altura = 200 if len(itens) <= 3 else 262
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{altura}" viewBox="0 0 1200 {altura}" role="img">'
        f'<title>Linguagens mais usadas</title><rect width="1200" height="{altura}" rx="20" fill="{INK}"/>'
        f'<clipPath id="b"><rect x="60" y="52" width="1080" height="44" rx="10"/></clipPath>'
        f'<g clip-path="url(#b)">{"".join(barra)}</g>'
        f'<g font-family="{FONTE}" font-size="32">{"".join(legenda)}</g></svg>\n'
    )


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    saida = Path(sys.argv[2])
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(desenhar(coletar(sys.argv[1])), encoding="utf-8")
