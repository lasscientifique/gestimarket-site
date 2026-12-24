"""Le site dans d'autres langues (anglais, arabe, portugais), refait à partir des pages françaises.

Chaque page française est découpée en morceaux de texte : titres, paragraphes, éléments de liste, cellules, liens et
boutons, textes alternatifs des images, description, données structurées (JSON-LD), texte des liens WhatsApp.
La traduction de chaque morceau est dans outils/traductions/<langue>.json ({"morceau français": "traduction"}).
Dans un morceau, les balises qui ont des attributs sont remplacées par un repère (<a1>…</a>, <img2>) et les icônes
par ⟦3⟧ : la traduction garde ces repères, les vraies balises sont remises ensuite.

Un morceau sans traduction reste en français ; la liste des morceaux à traduire est écrite dans
outils/traductions/a_traduire_<langue>.json. Une page n'est publiée dans une langue que si tous ses morceaux sont
traduits (sinon elle est signalée et sautée).

Les liens internes vont vers la page de la même langue quand elle existe. Chaque page reçoit les liens hreflang vers
ses autres langues et le menu « langue » de l'en-tête (repère <!--langues--> dans l'en-tête).

Règle des pages en arabe et en portugais : une note dit que le logiciel lui-même est en français et en anglais.
"""
import html
import json
import os
import re
from html.parser import HTMLParser
from urllib.parse import quote, unquote

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
TRAD = os.path.join(ICI, "traductions")
SITE = "https://gestimarket.shop"

LANGUES = {
    "fr": dict(nom="Français", court="FR", locale="fr_FR"),
    "en": dict(nom="English", court="EN", locale="en_US"),
    "ar": dict(nom="العربية", court="ع", locale="ar_AR", rtl=True,
               note="تطبيق GestiMarket نفسه متوفر باللغتين الفرنسية والإنجليزية. هذه الصفحة تعرّفك به بالعربية."),
    "pt": dict(nom="Português", court="PT", locale="pt_PT",
               note="A aplicação GestiMarket está disponível em francês e em inglês. Esta página apresenta-a em português."),
}
ORDRE = ["fr", "en", "ar", "pt"]

# Adresse de chaque page dans chaque langue (page française → page traduite). Une page absente d'une langue n'y est
# pas publiée ; ses liens restent vers la page française.
VENTE = {  # pages publiées en arabe et en portugais (D3 : les pages qui présentent et vendent GestiMarket)
    "/": "/", "/tarifs/": "/pricing/", "/plan-3d/": "/3d-plan/", "/videos/": "/videos/", "/telecharger/": "/download/",
    "/faq/": "/faq/", "/pays-et-paiements/": "/countries-and-payments/", "/a-propos/": "/about/",
    "/fonctionnement/": "/how-it-works/",
    "/logiciel-caisse-boutique/": "/shop-pos-software/",
    "/logiciel-superette-supermarche/": "/supermarket-pos-software/",
    "/logiciel-magasin-specialise/": "/specialty-store-software/",
    "/logiciel-gestion-depot/": "/wholesale-depot-software/",
    "/logiciel-restaurant-patisserie/": "/restaurant-bakery-pos-software/",
}
GUIDES_EN = {
    "gerer-stock-boutique": "manage-shop-stock",
    "vente-a-credit-dettes-clients": "credit-sales-customer-debts",
    "faire-inventaire-superette": "supermarket-stock-count",
    "orange-money-wave-caisse": "orange-money-wave-at-the-till",
    "caisse-sans-internet": "till-without-internet",
    "organiser-rayons-plan-magasin": "organise-aisles-shop-plan",
    "choisir-logiciel-caisse-mali": "choose-pos-software-mali",
    "commandes-a-l-avance-acompte": "advance-orders-deposit",
}
# Pages anglaises écrites à la main dans generer_site.py (contenu propre) : seuls l'en-tête et le pied sont traduits.
EN_A_LA_MAIN = {"/videos/": "/en/videos/", "/assistant-ia/": "/en/ai-assistant/", "/confidentialite/": "/en/privacy/",
                "/conditions/": "/en/terms/", "/essai/": "/en/trial/", "/conditions-essai/": "/en/trial-terms/"}
PAS_TRADUITES = ("/t/", "/autoriser/")


def chemins(langue, pages_fr):
    """{chemin français: chemin dans la langue} des pages publiées dans cette langue."""
    if langue == "fr":
        return {c: c for c in pages_fr}
    out = {}
    for c in pages_fr:
        if c.startswith(PAS_TRADUITES):
            continue
        if langue == "en":
            if c in EN_A_LA_MAIN:
                out[c] = EN_A_LA_MAIN[c]
            elif c in VENTE:
                out[c] = "/en" + VENTE[c]
            elif c == "/guides/":
                out[c] = "/en/guides/"
            elif c.startswith("/guides/") and c.split("/")[2] in GUIDES_EN:
                out[c] = f"/en/guides/{GUIDES_EN[c.split('/')[2]]}/"
        elif c in VENTE:
            out[c] = f"/{langue}" + VENTE[c]
    return out


# ───────────────────────────── analyse d'une page ─────────────────────────────
VIDES = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr", "param"}
BLOCS = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "figcaption", "td", "th", "dt", "dd", "summary", "label",
         "button", "caption", "title", "blockquote", "option", "legend"}
SEULS = {"a", "span", "strong", "em", "b", "small", "i"}      # morceau à part quand ils ne sont pas dans un bloc
IGNORES = {"script", "style", "svg", "noscript", "template", "code", "pre"}
SVG_TEXTES = {"text", "tspan", "title", "desc"}
LETTRE = re.compile(r"[a-zà-ÿ]{2}")


class Noeud:
    def __init__(self, tag, debut, interieur, attrs, parent):
        self.tag, self.debut, self.interieur, self.attrs, self.parent = tag, debut, interieur, dict(attrs), parent
        self.fin_interieur = self.fin = None
        self.enfants = []


class Analyse(HTMLParser):
    def __init__(self, texte):
        super().__init__(convert_charrefs=True)
        self.texte = texte
        self.lignes = [0] + [m.end() for m in re.finditer("\n", texte)]
        self.racine = Noeud("#racine", 0, 0, {}, None)
        self.pile = [self.racine]
        self.textes = []          # [début, fin, parent]
        self._texte = None
        self.feed(texte)
        self.close()
        self._clore(len(texte))

    def _pos(self):
        ligne, col = self.getpos()
        return self.lignes[ligne - 1] + col

    def _clore(self, p):
        if self._texte is not None:
            self._texte[1] = p
            self.textes.append(self._texte)
            self._texte = None

    def handle_starttag(self, tag, attrs):
        d = self._pos()
        self._clore(d)
        brut = self.get_starttag_text()
        n = Noeud(tag, d, d + len(brut), attrs, self.pile[-1])
        self.pile[-1].enfants.append(n)
        if tag in VIDES:
            n.fin_interieur = n.fin = n.interieur
        else:
            self.pile.append(n)

    def handle_startendtag(self, tag, attrs):
        d = self._pos()
        self._clore(d)
        brut = self.get_starttag_text()
        n = Noeud(tag, d, d + len(brut), attrs, self.pile[-1])
        n.fin_interieur = n.fin = n.interieur
        self.pile[-1].enfants.append(n)

    def handle_endtag(self, tag):
        d = self._pos()
        self._clore(d)
        f = self.texte.index(">", d) + 1
        for k in range(len(self.pile) - 1, 0, -1):
            if self.pile[k].tag == tag:
                for n in self.pile[k + 1:]:
                    n.fin_interieur = n.fin = d
                self.pile[k].fin_interieur, self.pile[k].fin = d, f
                del self.pile[k:]
                break

    def handle_data(self, data):
        if self._texte is None:
            self._texte = [self._pos(), None, self.pile[-1]]

    def handle_comment(self, data):
        self._clore(self._pos())

    def handle_decl(self, decl):
        self._clore(self._pos())


def dans(n, tags):
    while n is not None:
        if n.tag in tags:
            return True
        n = n.parent
    return False


def a_bloc(n):
    return any(e.tag in BLOCS or a_bloc(e) for e in n.enfants)


def sans_balises(brut):
    return html.unescape(re.sub(r"<svg\b.*?</svg>|<[^>]+>", " ", brut, flags=re.S))


def utile(texte):
    return bool(LETTRE.search(texte.lower()))


def jetons(brut):
    """Morceau HTML → (clé, table des repères). Icônes → ⟦n⟧, balises à attributs → <tagn>."""
    table, k = {}, 0

    def icone(m):
        nonlocal k
        k += 1
        table[f"⟦{k}⟧"] = m.group(0)
        return f"⟦{k}⟧"

    def balise(m):
        nonlocal k
        k += 1
        table[f"<{m.group(1)}{k}>"] = m.group(0)
        return f"<{m.group(1)}{k}>"

    s = re.sub(r"<svg\b.*?</svg>", icone, brut, flags=re.S)
    s = re.sub(r"<([a-zA-Z][a-zA-Z0-9]*)\s[^>]*>", balise, s)
    return re.sub(r"\s+", " ", s).strip(), table


def remettre(traduit, table):
    for jeton, vrai in table.items():
        traduit = traduit.replace(jeton, vrai)
    return traduit


# ───────────────────────────── traduction d'une page ─────────────────────────────
ATTRIBUTS = ("alt", "title", "aria-label", "placeholder")
META = {"description", "og:title", "og:description", "twitter:title", "twitter:description", "og:image:alt"}
CLES_LD = {"name", "description", "text", "headline", "caption", "alternateName", "slogan", "disambiguatingDescription"}


class Traducteur:
    def __init__(self, langue, carte):
        self.langue = langue
        self.carte = carte                      # {chemin français: chemin traduit}
        f = os.path.join(TRAD, f"{langue}.json")
        self.dico = json.load(open(f, encoding="utf-8")) if os.path.exists(f) else {}
        self.manquants = {}                     # {clé: page}

    def mot(self, cle, page):
        if not utile(sans_balises(cle)):
            return cle
        # même clé que le texte non échappé (la FAQ écrit l'apostrophe &#x27;) ; la traduction reste du HTML valide
        t = self.dico.get(cle)
        if t is None and "&#x27;" in cle:
            t = self.dico.get(cle.replace("&#x27;", "'"))
        if t is None:
            self.manquants.setdefault(cle, page)
            return cle
        return t

    def chemin(self, url):
        """Lien interne (/x/ ou https://gestimarket.shop/x/) vers la page de la même langue, si elle existe."""
        absolu = url.startswith(SITE + "/")
        p = url[len(SITE):] if absolu else url
        if not p.startswith("/") or p.startswith("//"):
            return url
        base, reste = re.match(r"([^#?]*)(.*)", p).groups()
        if base in self.carte:
            return (SITE if absolu else "") + self.carte[base] + reste
        return url

    def texte_ld(self, v, cle, page):
        if isinstance(v, dict):
            out = {}
            for k, x in v.items():
                if k == "inLanguage" and isinstance(x, str):
                    out[k] = self.langue
                elif k in ("url", "item", "@id", "contentUrl", "embedUrl") and isinstance(x, str):
                    out[k] = self.chemin(x)
                else:
                    out[k] = self.texte_ld(x, k, page)
            return out
        if isinstance(v, list):
            return [self.texte_ld(x, cle, page) for x in v]
        if isinstance(v, str) and cle in CLES_LD:
            # texte échappé dans le JSON (&#x27;…) : même clé que le texte visible de la page
            return html.unescape(self.mot(html.unescape(re.sub(r"\s+", " ", v).strip()), page))
        return v

    def page(self, texte, page, hors_main=False):
        """Traduit une page (ou seulement l'en-tête, le fil et le pied si hors_main)."""
        a = Analyse(texte)
        remplacements = []
        segments = []

        def visite(n, dans_main):
            for e in n.enfants:
                if e.fin is None:
                    continue
                m = dans_main or e.tag == "main"
                if e.tag == "script" and e.attrs.get("type") == "application/ld+json":
                    if not hors_main:
                        brut = texte[e.interieur:e.fin_interieur]
                        donnees = json.loads(brut.replace("<\\/", "</"))
                        neuf = json.dumps(self.texte_ld(donnees, "", page), ensure_ascii=False, indent=1)
                        remplacements.append((e.interieur, e.fin_interieur, "\n" + neuf.replace("</", "<\\/") + "\n"))
                    continue
                if e.tag in IGNORES:
                    continue
                if hors_main and (m or e.tag == "head"):
                    continue
                brut = texte[e.interieur:e.fin_interieur]
                if (e.tag in BLOCS or e.tag in SEULS) and not a_bloc(e) and utile(sans_balises(brut)):
                    segments.append((e.interieur, e.fin_interieur))
                    e.segment = True
                    continue
                visite(e, m)

        visite(a.racine, False)

        def couvert(n):
            while n is not None:
                if getattr(n, "segment", False):
                    return True
                n = n.parent
            return False

        for d, f, parent in a.textes:
            # les schémas (SVG) gardent leurs dessins ; seuls leurs textes sont traduits
            texte_svg = parent is not None and parent.tag in SVG_TEXTES and dans(parent, {"svg"}) \
                and not dans(parent, IGNORES - {"svg"})
            if (dans(parent, IGNORES) and not texte_svg) or couvert(parent) \
                    or (hors_main and dans(parent, {"main", "head"})):
                continue
            if utile(html.unescape(texte[d:f])):
                segments.append((d, f))
        for d, f in segments:
            brut = texte[d:f]
            avant, coeur, apres = re.match(r"(\s*)(.*?)(\s*)$", brut, re.S).groups()
            cle, table = jetons(coeur)
            remplacements.append((d, f, avant + remettre(self.mot(cle, page), table) + apres))
        texte = appliquer(texte, remplacements)
        return self.attributs(texte, page, hors_main)

    def attributs(self, texte, page, hors_main=False):
        """Textes des attributs, liens internes, liens WhatsApp, langue de la page. hors_main : la page est déjà
        traduite (écrite à la main), seuls les textes de l'en-tête et du pied le sont ici."""
        a = Analyse(texte)
        remplacements = []

        def visite(n):
            for e in n.enfants:
                if e.tag in ("script", "style"):
                    continue
                brut = texte[e.debut:e.interieur]
                neuf = brut
                for nom, val in e.attrs.items():
                    if val is None:
                        continue
                    nouveau = val
                    deja = hors_main and dans(e, {"main", "head"})
                    if deja and (nom in ATTRIBUTS or nom == "content" or "wa.me/" in val):
                        nouveau = self.chemin(val) if nom == "content" and e.attrs.get("property") == "og:url" else val
                    elif nom in ATTRIBUTS or (nom == "content" and (e.attrs.get("name") in META or e.attrs.get("property") in META)):
                        nouveau = self.mot(re.sub(r"\s+", " ", val).strip(), page)
                    elif nom == "href" and "wa.me/" in val and "text=" in val:
                        debut, msg = val.split("text=", 1)
                        nouveau = debut + "text=" + quote(self.mot(unquote(msg), page))
                    elif nom == "href" or (nom == "content" and e.attrs.get("property") == "og:url"):
                        nouveau = self.chemin(val)
                    elif nom == "property" and val == "og:locale":
                        pass
                    if nouveau != val:
                        neuf = remplacer_attribut(neuf, nom, val, nouveau)
                if e.tag == "meta" and e.attrs.get("property") == "og:locale":
                    neuf = remplacer_attribut(neuf, "content", e.attrs.get("content", ""), LANGUES[self.langue]["locale"])
                if e.tag == "html":
                    neuf = f'<html lang="{self.langue}"' + (' dir="rtl"' if LANGUES[self.langue].get("rtl") else "") + ">"
                if neuf != brut:
                    remplacements.append((e.debut, e.interieur, neuf))
                visite(e)

        visite(a.racine)
        return appliquer(texte, remplacements)


def remplacer_attribut(balise, nom, ancien, nouveau):
    for q in ('"', "'"):
        for forme in (html.escape(ancien, quote=True), ancien, html.escape(ancien, quote=False)):
            motif = f"{nom}={q}{forme}{q}"
            if motif in balise:
                return balise.replace(motif, f'{nom}="{html.escape(nouveau, quote=True)}"', 1)
    return balise


def appliquer(texte, remplacements):
    for d, f, neuf in sorted(remplacements, key=lambda r: r[0], reverse=True):
        texte = texte[:d] + neuf + texte[f:]
    return texte


# ───────────────────────────── menu des langues, hreflang ─────────────────────────────
GLOBE = ('<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10"/>'
         '<path d="M2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20"/></svg>')
ETIQUETTE = {"fr": "Langue", "en": "Language", "ar": "اللغة", "pt": "Idioma"}


def menu(langue, versions):
    liens = "".join(
        f'<a href="{versions[l]}" hreflang="{l}" lang="{l}"' + (' aria-current="true"' if l == langue else "") +
        f'>{LANGUES[l]["nom"]}</a>' for l in ORDRE if l in versions)
    return (f'<details class="langues"><summary aria-label="{ETIQUETTE[langue]}">{GLOBE}'
            f'<span>{LANGUES[langue]["court"]}</span></summary><div>{liens}</div></details>')


def poser_langues(texte, langue, versions):
    texte = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?', "", texte)
    texte = re.sub(r'<details class="langues">.*?</details>', "<!--langues-->", texte, flags=re.S)
    liens = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{versions[l]}">\n' for l in ORDRE if l in versions)
    if len(versions) > 1:
        liens += f'<link rel="alternate" hreflang="x-default" href="{SITE}{versions.get("fr", next(iter(versions.values())))}">\n'
        texte = texte.replace('<meta property="og:type"', liens + '<meta property="og:type"', 1)
    return texte.replace("<!--langues-->", menu(langue, versions) if len(versions) > 1 else "", 1)


def note(texte, langue):
    n = LANGUES[langue].get("note")
    if not n or 'class="note-langue"' in texte:
        return texte
    return texte.replace("<main>", f'<main>\n<p class="note-langue wrap">{html.escape(n)}</p>', 1)


def nombres_rtl(texte):
    """Dans une page écrite de droite à gauche, « 5 000 » s'affiche « 000 5 » et le numéro de téléphone est inversé.
    Une espace insécable garde les groupes de chiffres dans l'ordre ; le numéro est isolé (<bdi dir="ltr">).
    Seul le texte affiché change : ni les balises, ni les scripts (JSON-LD)."""
    def un(m):
        t = m.group(0)
        if t.startswith("<"):
            return t
        t = re.sub(r"(?<=\d) (?=\d{3}(?!\d| \d\d(?!\d)))", "\u00a0", t)
        return re.sub(r"\+223(?: \d\d){4}", lambda n: f'<bdi dir="ltr">{n.group(0).replace(" ", chr(0xa0))}</bdi>', t)
    return re.sub(r"<(script|style|title)\b.*?</\1>|<[^>]+>|[^<]+", un, texte, flags=re.S)


# ───────────────────────────── tout le site ─────────────────────────────
def lire(chemin):
    return open(os.path.join(RACINE, chemin.strip("/"), "index.html"), encoding="utf-8").read()


def ecrire_page(chemin, texte):
    dossier = os.path.join(RACINE, chemin.strip("/"))
    os.makedirs(dossier, exist_ok=True)
    with open(os.path.join(dossier, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)


def generer(pages, langues=("en", "ar", "pt")):
    """pages : [(chemin, priorité)] déjà écrites (françaises, et anglaises écrites à la main).
    Écrit les pages traduites, pose les menus de langue et les hreflang partout ; rend les pages ajoutées."""
    pages_fr = [c for c, _ in pages if not c.startswith("/en/")]
    prio = dict(pages)
    cartes = {l: chemins(l, pages_fr) for l in ["fr", *langues]}
    publiees = {"fr": set(pages_fr)}
    ajoutees, bilan = [], []
    os.makedirs(TRAD, exist_ok=True)
    for l in langues:
        tr = Traducteur(l, {})
        tr.carte = cartes[l]
        publiees[l] = set()
        sautees = []
        for c_fr, c_l in cartes[l].items():
            if l == "en" and c_fr in EN_A_LA_MAIN:
                texte = tr.page(lire(c_l), c_l, hors_main=True)
                ecrire_page(c_l, texte)
                publiees[l].add(c_fr)
                continue
            avant = len(tr.manquants)
            texte = tr.page(lire(c_fr), c_fr)
            if len(tr.manquants) > avant:
                sautees.append(c_fr)
                continue
            texte = note(texte, l)
            ecrire_page(c_l, nombres_rtl(texte) if LANGUES[l].get("rtl") else texte)
            publiees[l].add(c_fr)
            ajoutees.append((c_l, prio.get(c_fr, "0.5")))
        a_faire = os.path.join(TRAD, f"a_traduire_{l}.json")
        if tr.manquants:
            json.dump({k: "" for k in tr.manquants}, open(a_faire, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        elif os.path.exists(a_faire):
            os.remove(a_faire)
        bilan.append(f"  {l} : {len(publiees[l])} page(s)" + (f", {len(sautees)} en attente de traduction "
                     f"({len(tr.manquants)} morceaux dans traductions/a_traduire_{l}.json)" if sautees else ""))
    # menus de langue et hreflang sur toutes les pages
    for c_fr in pages_fr:
        versions = {l: cartes[l][c_fr] for l in ["fr", *langues] if c_fr in publiees.get(l, ()) and c_fr in cartes[l]}
        for l, c in versions.items():
            ecrire_page(c, poser_langues(lire(c), l, versions))
    print("Langues :\n" + "\n".join(bilan))
    return ajoutees
