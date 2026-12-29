"""Gera assets/cards/stack.svg: card das tecnologias com os ícones embutidos.

Os ícones vêm do skill-icons (licença MIT) e ficam dentro do SVG, porque o
GitHub não carrega imagens externas de dentro de um SVG.

Uso: py -3 ferramentas/gerar_stack.py
"""
import pathlib
import re
import urllib.request

TANDPFUN = "https://raw.githubusercontent.com/tandpfun/skill-icons/main/icons/{}.svg"
LELOUCH = "https://raw.githubusercontent.com/LelouchFR/skill-icons/main/assets/{}.svg"

GRUPOS = [
    ("Linguagens", [("Python", TANDPFUN, "Python-Dark"), ("JavaScript", TANDPFUN, "JavaScript"),
                    ("HTML5", TANDPFUN, "HTML"), ("CSS3", TANDPFUN, "CSS")]),
    ("Automação e testes", [("Playwright", LELOUCH, "playwright-auto"), ("pytest", LELOUCH, "pytest-auto"),
                            ("Pydantic", LELOUCH, "pydantic-auto")]),
    ("Ferramentas", [("Git", TANDPFUN, "Git"), ("GitHub", TANDPFUN, "Github-Dark"),
                     ("Windows", TANDPFUN, "Windows-Dark"), ("Claude", LELOUCH, "claude-auto")]),
]

LARGURA, ALTURA = 830, 190
ICONE, ESPACO, ENTRE_GRUPOS = 52, 12, 56
FONTE = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"


def baixar(url: str) -> str:
    with urllib.request.urlopen(url, timeout=20) as resposta:
        return resposta.read().decode("utf-8")


def embutir(svg: str, prefixo: str, x: float, y: float, nome: str) -> str:
    svg = re.sub(r"<style>.*?</style>", "", svg, flags=re.S)  # tira o tema claro/escuro automático
    svg = re.sub(r'\sid="[^"]*"(?=[^>]*viewBox|[^<]*xmlns)', "", svg, count=1)  # id da raiz
    ids = set(re.findall(r'id="([^"]+)"', svg))
    for i in ids:  # ids únicos por ícone para os degradês não se misturarem
        svg = svg.replace(f'id="{i}"', f'id="{prefixo}-{i}"').replace(f"#{i})", f"#{prefixo}-{i})")
        svg = svg.replace(f'href="#{i}"', f'href="#{prefixo}-{i}"')
    svg = re.sub(r'<svg\b[^>]*>', f'<svg x="{x}" y="{y}" width="{ICONE}" height="{ICONE}" viewBox="0 0 256 256">'
                 f'<title>{nome}</title>', svg, count=1)
    return svg


def main() -> None:
    larguras = [len(itens) * ICONE + (len(itens) - 1) * ESPACO for _, itens in GRUPOS]
    x = (LARGURA - sum(larguras) - ENTRE_GRUPOS * (len(GRUPOS) - 1)) / 2
    partes, divisorias = [], []
    for g, ((titulo, itens), largura) in enumerate(zip(GRUPOS, larguras)):
        partes.append(f'<text x="{x + largura / 2}" y="98" text-anchor="middle" font-family="{FONTE}" '
                      f'font-size="14" fill="#c9d1d9">{titulo}</text>')
        for n, (nome, base, arquivo) in enumerate(itens):
            partes.append(embutir(baixar(base.format(arquivo)), f"i{g}{n}", x + n * (ICONE + ESPACO), 114, nome))
        x += largura + ENTRE_GRUPOS
        if g < len(GRUPOS) - 1:
            divisorias.append(f'<line x1="{x - ENTRE_GRUPOS / 2}" y1="86" x2="{x - ENTRE_GRUPOS / 2}" y2="166" '
                              f'stroke="#312e81"/>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LARGURA} {ALTURA}" width="{LARGURA}" height="{ALTURA}" role="img" aria-labelledby="t">
  <title id="t">Com o que eu trabalho: Python, JavaScript, HTML5, CSS3, Playwright, pytest, Pydantic, Git, GitHub, Windows e Claude</title>
  <defs>
    <linearGradient id="fundo" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#1e1b4b"/>
    </linearGradient>
  </defs>
  <rect x="0.5" y="0.5" width="{LARGURA - 1}" height="{ALTURA - 1}" rx="10" fill="url(#fundo)" stroke="#312e81"/>
  <text x="28" y="46" font-family="{FONTE}" font-size="20" font-weight="600" fill="#60a5fa">Com o que eu trabalho</text>
  {"".join(divisorias)}
  {"".join(partes)}
</svg>
'''
    destino = pathlib.Path(__file__).resolve().parent.parent / "assets" / "cards" / "stack.svg"
    destino.write_text(svg, encoding="utf-8")
    assert svg.count("<title>") == sum(len(i) for _, i in GRUPOS), "faltou ícone no card"
    print(f"ok: {destino}")


if __name__ == "__main__":
    main()
