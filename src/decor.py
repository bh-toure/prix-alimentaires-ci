"""Décor du tableau de bord : cabosses, fèves et feuilles de cacao dessinées en SVG, animées en 3D avec du CSS.

Tout est dessiné ici (aucune image téléchargée) pour rester léger et dans les couleurs du site.
"""
import itertools

_compteur = itertools.count()

# Dégradés : (clair, moyen, foncé)
TEINTES_CABOSSE = {
    "orange": ("#F9C98A", "#E8873A", "#C4651F"),
    "vert": ("#CDEBD7", "#5FAE7E", "#2E8B57"),
    "jaune": ("#FBE3A6", "#EDB45A", "#D48A2E"),
}


def cabosse(teinte: str = "orange") -> str:
    """Une cabosse de cacao vue de côté, avec ses sillons."""
    n = next(_compteur)
    c1, c2, c3 = TEINTES_CABOSSE[teinte]
    return f"""<svg viewBox="0 -10 120 232" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="cab{n}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{c1}"/><stop offset=".55" stop-color="{c2}"/><stop offset="1" stop-color="{c3}"/>
    </linearGradient>
  </defs>
  <path d="M60 6 C 62 -2 66 -6 72 -8" stroke="#3E7A55" stroke-width="5" stroke-linecap="round" fill="none"/>
  <path d="M60 8 C 92 18 108 70 104 120 C 100 170 82 205 60 214 C 38 205 20 170 16 120 C 12 70 28 18 60 8 Z"
        fill="url(#cab{n})"/>
  <g fill="none" stroke="rgba(60,35,15,.16)" stroke-width="2.2" stroke-linecap="round">
    <path d="M60 12 C 60 80 60 150 60 210"/>
    <path d="M58 12 C 40 60 38 160 54 209"/>
    <path d="M62 12 C 80 60 82 160 66 209"/>
    <path d="M56 13 C 28 52 24 168 48 206"/>
    <path d="M64 13 C 92 52 96 168 72 206"/>
  </g>
  <ellipse cx="42" cy="82" rx="8" ry="38" fill="white" opacity=".28" transform="rotate(-8 42 82)"/>
</svg>"""


def feve() -> str:
    """Une fève de cacao."""
    n = next(_compteur)
    return f"""<svg viewBox="0 0 40 60" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="fev{n}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#E2B285"/><stop offset="1" stop-color="#A86A3D"/>
    </linearGradient>
  </defs>
  <ellipse cx="20" cy="30" rx="15" ry="24" fill="url(#fev{n})"/>
  <path d="M20 8 C 14 22 14 38 20 52" stroke="rgba(255,255,255,.45)" stroke-width="2" fill="none" stroke-linecap="round"/>
  <ellipse cx="14" cy="20" rx="3" ry="8" fill="white" opacity=".25"/>
</svg>"""


def feuille() -> str:
    """Une feuille de cacaoyer."""
    n = next(_compteur)
    return f"""<svg viewBox="0 0 80 180" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="feu{n}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#BFE3CB"/><stop offset="1" stop-color="#2E8B57"/>
    </linearGradient>
  </defs>
  <path d="M40 4 C 74 40 76 120 40 176 C 4 120 6 40 40 4 Z" fill="url(#feu{n})"/>
  <g stroke="rgba(255,255,255,.5)" stroke-width="1.6" fill="none" stroke-linecap="round">
    <path d="M40 10 L40 170"/>
    <path d="M40 50 L58 36"/><path d="M40 50 L22 36"/>
    <path d="M40 85 L62 68"/><path d="M40 85 L18 68"/>
    <path d="M40 120 L60 104"/><path d="M40 120 L20 104"/>
  </g>
</svg>"""


# Éléments du fond : (dessin, gauche, haut, largeur en px, opacité, durée en s, décalage en s, angle, flou en px, animation)
_FOND = [
    ("cabosse:orange", "-3vw", "12vh", 150, .55, 26, 0, -18, 0, "flotte3d"),
    ("feuille", "1vw", "56vh", 110, .45, 30, -6, 24, 0, "flotte3d"),
    ("feve", "14vw", "88vh", 40, .55, 22, -3, 10, 0, "tourne3d"),
    ("cabosse:vert", "90vw", "4vh", 130, .50, 28, -9, 20, 0, "flotte3d"),
    ("feve", "95vw", "40vh", 36, .55, 19, -2, -14, 0, "tourne3d"),
    ("cabosse:jaune", "88vw", "66vh", 170, .45, 32, -14, -26, 0, "flotte3d"),
    ("feuille", "66vw", "84vh", 120, .35, 34, -4, -60, 1, "flotte3d"),
    ("feve", "44vw", "92vh", 30, .40, 24, -11, 40, 1, "tourne3d"),
    ("cabosse:orange", "50vw", "-6vh", 90, .30, 36, -18, 70, 1.5, "flotte3d"),
    ("feve", "30vw", "2vh", 26, .40, 20, -7, -30, 1, "tourne3d"),
    ("feuille", "96vw", "88vh", 90, .40, 29, -12, -35, 0, "flotte3d"),
    ("feve", "24vw", "46vh", 24, .30, 26, -15, 15, 2, "tourne3d"),
    ("cabosse:vert", "38vw", "56vh", 110, .22, 38, -20, 35, 2.5, "flotte3d"),
    ("feuille", "58vw", "30vh", 100, .20, 40, -8, -20, 2.5, "flotte3d"),
    ("cabosse:jaune", "74vw", "36vh", 80, .22, 33, -25, -40, 2, "flotte3d"),
]


def _compact(html: str) -> str:
    """Tout sur une ligne : Streamlit lit le HTML comme du Markdown, et une ligne indentée deviendrait du code."""
    return " ".join(html.split())


def _dessin(nom: str) -> str:
    if nom.startswith("cabosse"):
        return cabosse(nom.split(":")[1])
    return feve() if nom == "feve" else feuille()


def fond_anime() -> str:
    """Le calque de fond : des éléments de cacao qui flottent et tournent doucement en 3D."""
    elements = []
    for nom, x, y, l, o, d, dec, r, flou, anim in _FOND:
        style = (f"left:{x};top:{y};width:{l}px;opacity:{o};animation-name:{anim};animation-duration:{d}s;"
                 f"animation-delay:{dec}s;--r:{r}deg;filter:blur({flou}px)")
        elements.append(f'<div class="decor-item" style="{style}">{_dessin(nom)}</div>')
    return _compact('<div class="decor-fond" aria-hidden="true">' + "".join(elements) + "</div>")


def illustration_bandeau() -> str:
    """La composition animée à droite du bandeau : une grande cabosse qui pivote, une feuille et des fèves."""
    return _compact(
        '<div class="bandeau-art" aria-hidden="true">'
        f'<div class="art-feuille">{feuille()}</div>'
        f'<div class="art-cabosse">{cabosse("orange")}</div>'
        f'<div class="art-cabosse2">{cabosse("vert")}</div>'
        f'<div class="art-feve f1">{feve()}</div>'
        f'<div class="art-feve f2">{feve()}</div>'
        f'<div class="art-feve f3">{feve()}</div>'
        "</div>"
    )


CSS = """
  html, body {{ background: {CREME}; }}
  .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] {{ background: transparent !important; }}
  .stApp {{ background:
      radial-gradient(1100px 600px at 0% 0%, rgba(246,201,160,.45), transparent 60%),
      radial-gradient(900px 600px at 100% 100%, rgba(168,213,186,.45), transparent 60%),
      {CREME} !important; }}

  .decor-fond {{ position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden; perspective: 900px; }}
  .decor-item {{ position: absolute; transform-style: preserve-3d; animation-timing-function: ease-in-out;
                 animation-iteration-count: infinite; will-change: transform; }}
  .decor-item svg, .bandeau-art svg {{ width: 100%; height: auto; display: block;
                                       filter: drop-shadow(0 10px 14px rgba(90,60,30,.18)); }}
  @keyframes flotte3d {{
    0%   {{ transform: translate3d(0,0,0) rotateX(0deg) rotateY(0deg) rotate(var(--r)); }}
    33%  {{ transform: translate3d(14px,-28px,40px) rotateX(16deg) rotateY(32deg) rotate(calc(var(--r) + 7deg)); }}
    66%  {{ transform: translate3d(-12px,-12px,-30px) rotateX(-12deg) rotateY(-26deg) rotate(calc(var(--r) - 6deg)); }}
    100% {{ transform: translate3d(0,0,0) rotateX(0deg) rotateY(0deg) rotate(var(--r)); }}
  }}
  @keyframes tourne3d {{
    0%   {{ transform: translate3d(0,0,0) rotateY(0deg) rotate(var(--r)); }}
    50%  {{ transform: translate3d(0,-24px,30px) rotateY(180deg) rotate(calc(var(--r) + 20deg)); }}
    100% {{ transform: translate3d(0,0,0) rotateY(360deg) rotate(var(--r)); }}
  }}

  .block-container {{ position: relative; z-index: 1; background: rgba(255,255,255,.74);
                      border-radius: 28px; margin-top: 1.2rem; margin-bottom: 1.5rem; width: calc(100% - 3rem);
                      box-shadow: 0 20px 60px rgba(60,45,25,.10), 0 0 0 1px rgba(236,230,220,.9); }}
  [data-testid="stVegaLiteChart"], [data-testid="stDeckGlJsonChart"] {{ background: rgba(255,255,255,.93);
                      border-radius: 16px; box-shadow: 0 0 0 1px rgba(236,230,220,.8); }}
  [data-testid="stExpander"] details {{ background: rgba(255,255,255,.9); border-radius: 12px; }}
  [data-testid="stSidebar"] {{ background: rgba(251,247,241,.92) !important; backdrop-filter: blur(6px); }}

  .bandeau {{ position: relative; overflow: hidden; display: flex; align-items: center; min-height: 170px; }}
  .bandeau-texte {{ position: relative; z-index: 2; max-width: 62%; }}
  .bandeau-art {{ position: absolute; right: 2%; top: 0; bottom: 0; width: 34%; perspective: 700px; z-index: 1; }}
  .bandeau-art > div {{ position: absolute; transform-style: preserve-3d; animation-iteration-count: infinite;
                        animation-timing-function: ease-in-out; }}
  .art-cabosse  {{ width: 80px;  right: 30%; top: 4%;  animation: pivote 9s infinite ease-in-out; }}
  .art-cabosse2 {{ width: 66px;  right: 8%;  top: 30%; animation: pivote 11s -4s infinite ease-in-out; opacity: .9; }}
  .art-feuille  {{ width: 70px;  right: 52%; top: 18%; animation: balance 8s infinite ease-in-out; opacity: .85; }}
  .art-feve     {{ width: 22px; animation: tourne3d 7s infinite ease-in-out; }}
  .art-feve.f1  {{ right: 22%; top: 70%; --r: 20deg; }}
  .art-feve.f2  {{ right: 46%; top: 66%; --r: -30deg; animation-duration: 9s; animation-delay: -3s; }}
  .art-feve.f3  {{ right: 4%;  top: 10%; --r: 60deg; width: 18px; animation-duration: 8s; animation-delay: -5s; }}
  @keyframes pivote {{
    0%   {{ transform: translateY(0) rotateY(-35deg) rotateZ(-14deg); }}
    50%  {{ transform: translateY(-12px) rotateY(35deg) rotateZ(-6deg); }}
    100% {{ transform: translateY(0) rotateY(-35deg) rotateZ(-14deg); }}
  }}
  @keyframes balance {{
    0%, 100% {{ transform: rotateZ(-38deg) rotateX(0deg); }}
    50%      {{ transform: rotateZ(-26deg) rotateX(28deg) translateY(-6px); }}
  }}
  @media (max-width: 900px) {{ .bandeau-art {{ display: none; }} .bandeau-texte {{ max-width: 100%; }} }}
  @media (prefers-reduced-motion: reduce) {{
    .decor-item, .bandeau-art > div {{ animation: none !important; }}
  }}
"""
