#!/usr/bin/env python3
"""Génère les pages du site gestimarket.shop, plus sitemap.xml, robots.txt et llms.txt.

    python outils/generer_site.py

Pages écrites ici : accueil, plan-3d, tarifs, fonctionnement, faq, les 4 pages par type de commerce,
pays-et-paiements, a-propos, la rubrique guides/ (articles dans outils/guides.py), assistant-ia, et en anglais
en/ai-assistant ; confidentialite, conditions, en/privacy et en/terms reprennent les textes livrés avec
l'application (gestimarket-src/gestimarket/docs/conditions, ou le dossier donné par GM_APP_DOCS).
Demande d'essai gratuit : essai/ et en/trial/, avec leurs conditions conditions-essai/ et en/trial-terms/ (contenu dans
outils/essai.py ; script assets/essai.js ; les fichiers Word et PDF du dossier essai/ viennent de
gestion market/fiche_essai/generer_word.py).
Écrites à la main (seul leur en-tête est remis à jour) : telecharger/. Non touchées : t/, autoriser/ (page d'accord
de l'assistant IA) et 404.html.

Règle : n'annoncer que ce que GestiMarket fait vraiment (vérifié dans le code et le manuel). Pas de faux
témoignages : la section « Ils utilisent GestiMarket » n'arrive qu'avec l'accord écrit de vraies boutiques.
Images : uniquement de vraies captures de l'application (boutique de démonstration « Supérette Le Bon Prix »).
"""
import html
import json
import os
import re
from urllib.parse import quote

import essai
import langues
from guides import GUIDES, PUBLIE as GUIDES_PUBLIE

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://gestimarket.shop"
DATE = "2026-12-25"  # dernière mise à jour du contenu (sitemap)
WA_NUM = "22397126202"
TEL = "+22397126202"
TEL_LISIBLE = "+223 97 12 62 02"
EMAIL = "edendev.gestimarket@gmail.com"
YOUTUBE = "https://www.youtube.com/@Gestimarket"  # chaîne YouTube d'Eden Dev (vidéos de GestiMarket)
INDEXNOW_KEY = "00dce46399701ce038f4389d8470038e"
MANUEL = "https://github.com/lasscientifique/gestimarket/releases/download/aide/GestiMarket_manuel_fr.pdf"
MCP_URL = "https://mcp.gestimarket.shop/mcp"  # connecteur de l'assistant IA (0.41)
APP_DOCS = os.environ.get("GM_APP_DOCS") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "gestimarket-src", "gestimarket", "docs", "conditions")

# Assistant boutique (0.44) : ses tarifs ne sont montrés sur la page Tarifs que lorsqu'il est ouvert à toutes les boutiques
# (Console Eden Dev, « ai_enabled »). Avant, seul ce qu'il fait des données est expliqué. Mêmes chiffres que gm_config.
# À l'ouverture : mettre True, relancer l'outil (déjà traduit), et revoir la page d'essai (essai.py : « restent »).
ASSISTANT_OUVERT = False

PRIX = [  # gm_plans (Supabase), FCFA par mois
    ("STARTER", 5000, "1 poste (un PC ou un téléphone)"),
    ("PRO", 18000, "3 postes, serveur de la boutique, accès par Internet, écran client"),
    ("BUSINESS", 50000, "10 postes, toutes les fonctions"),
]


def wa(texte):
    return f"https://wa.me/{WA_NUM}?text={quote(texte)}"


WA_DEMO = wa("Bonjour Eden Dev, je voudrais une démonstration de GestiMarket pour ma boutique.")


def fcfa(n):
    return f"{n:,}".replace(",", " ") + " FCFA"


# ───────────────────────────── icônes (traits, comme le reste du site) ─────────────────────────────
I = {
    "play": '<rect x="2" y="5" width="20" height="14" rx="4"/><polygon points="10 9 15 12 10 15 10 9"/>',
    "scan": '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><line x1="7" y1="12" x2="17" y2="12"/>',
    "box": '<path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/>',
    "card": '<rect x="1" y="4" width="22" height="16" rx="2"/><line x1="1" y1="10" x2="23" y2="10"/>',
    "users": '<path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    "wifi": '<path d="M5 12.55a11 11 0 0 1 14.08 0"/><path d="M1.42 9a16 16 0 0 1 21.16 0"/><path d="M8.53 16.11a6 6 0 0 1 6.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/>',
    "map": '<polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/>',
    "chart": '<line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "search": '<circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>',
    "devices": '<rect x="2" y="4" width="14" height="10" rx="2"/><line x1="6" y1="18" x2="12" y2="18"/><rect x="17" y="8" width="5" height="12" rx="1"/>',
    "store": '<path d="M3 9l1.5-5h15L21 9"/><path d="M3 9h18v2a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0z"/><path d="M5 13v8h14v-8"/><path d="M10 21v-5h4v5"/>',
    "cart": '<circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/>',
    "tag": '<path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/>',
    "utensils": '<path d="M3 2v7c0 1.1.9 2 2 2h4a2 2 0 0 0 2-2V2"/><path d="M7 2v20"/><path d="M21 15V2a5 5 0 0 0-5 5v6c0 1.1.9 2 2 2h3Zm0 0v7"/>',
    "truck": '<rect x="1" y="3" width="15" height="13"/><polygon points="16 8 20 8 23 11 23 16 16 16 16 8"/><circle cx="5.5" cy="18.5" r="2.5"/><circle cx="18.5" cy="18.5" r="2.5"/>',
    "download": '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>',
    "chat": '<path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>',
    "phone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "clipboard": '<rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>',
    "save": '<path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"/><polyline points="17 21 17 13 7 13 7 21"/><polyline points="7 3 7 8 15 8"/>',
}


def ico(nom):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{I[nom]}</svg>')


def carte(icone, titre, texte, lien=None):
    tete = f'<h3><span class="ico">{ico(icone)}</span>{titre}</h3>'
    if lien:
        return f'<a class="card" href="{lien}">{tete}<p>{texte}</p><span class="more">En savoir plus →</span></a>'
    return f'<div class="card">{tete}<p>{texte}</p></div>'


def coches(items):
    return '<ul class="checks">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def capture(src, alt, legende=None, largeur=None, hauteur=None, charge="lazy"):
    dim = f' width="{largeur}" height="{hauteur}"' if largeur else ""
    leg = f"<figcaption>{legende}</figcaption>" if legende else ""
    return (f'<figure><div class="shot"><img src="/assets/img/{src}" alt="{html.escape(alt)}"{dim} '
            f'loading="{charge}" decoding="async"></div>{leg}</figure>')


BOUTONS_DEMO = f"""<div class="btns">
        <a class="btn btn-primary" href="{WA_DEMO}" rel="noopener">{ico("chat")}Demander une démonstration</a>
        <a class="btn btn-light" href="tel:{TEL}">{ico("phone")}Appeler {TEL_LISIBLE}</a>
      </div>"""


def bandeau_demo(titre="Voir GestiMarket dans votre boutique",
                 texte="Eden Dev vous montre GestiMarket avec vos produits, sur votre PC ou votre téléphone. Écrivez-nous sur WhatsApp."):
    return f"""<section class="block"><div class="wrap"><div class="cta-band">
    <div><h2>{titre}</h2><p>{texte}</p></div>
    <div class="btns">
      <a class="btn btn-primary" href="{WA_DEMO}" rel="noopener">{ico("chat")}Demander une démonstration</a>
      <a class="btn btn-outline" href="/essai/">{ico("clipboard")}Demander un essai gratuit</a>
      <a class="btn btn-outline" href="/telecharger/">{ico("download")}Télécharger</a>
    </div></div></div></section>"""


# ───────────────────────────── données structurées (JSON-LD) ─────────────────────────────
ORG = {
    "@type": "Organization",
    "@id": f"{SITE}/#eden-dev",
    "name": "Eden Dev",
    "url": f"{SITE}/",
    "logo": f"{SITE}/assets/icon-512.png",
    "email": EMAIL,
    "telephone": TEL,
    "description": ("Eden Dev est l'éditeur malien de GestiMarket, logiciel de caisse, de gestion de stock et de plan 2D/3D "
                    "du magasin pour les commerces d'Afrique de l'Ouest."),
    "address": {"@type": "PostalAddress", "addressCountry": "ML"},
    "areaServed": ["Mali", "Sénégal", "Côte d'Ivoire", "Burkina Faso", "Niger", "Guinée", "Togo", "Bénin"],
    "knowsLanguage": ["fr", "en"],
    "contactPoint": [{
        "@type": "ContactPoint", "contactType": "customer support", "telephone": TEL, "email": EMAIL,
        "availableLanguage": ["French", "English"],
    }],
    "sameAs": [YOUTUBE, "https://github.com/lasscientifique/gestimarket"],
}
WEBSITE = {
    "@type": "WebSite", "@id": f"{SITE}/#site", "url": f"{SITE}/", "name": "GestiMarket",
    "inLanguage": "fr", "publisher": {"@id": ORG["@id"]},
}
APP = {
    "@type": "SoftwareApplication",
    "@id": f"{SITE}/#gestimarket",
    "name": "GestiMarket",
    "alternateName": "GestiMarket par Eden Dev",
    "description": ("Logiciel de caisse, de gestion de stock et de plan 2D/3D du magasin pour boutiques, "
                    "supérettes, supermarchés, grossistes, magasins spécialisés, restaurants et pâtisseries. Fonctionne sans Internet, "
                    "avec plusieurs caisses sur le Wi-Fi de la boutique."),
    "applicationCategory": "BusinessApplication",
    "applicationSubCategory": "Logiciel de caisse (point de vente) et gestion de stock",
    "operatingSystem": "Windows 10, Windows 11, Android 7 ou plus récent",
    "inLanguage": ["fr", "en"],
    "url": f"{SITE}/",
    "downloadUrl": f"{SITE}/telecharger/",
    "image": f"{SITE}/assets/img/plan-3d-magasin.jpg",
    "screenshot": [f"{SITE}/assets/img/{x}" for x in
                   ("plan-3d-magasin.jpg", "localiser-produit.jpg", "caisse.jpg", "ecran-client.jpg", "benefice.jpg")],
    "featureList": [
        "Caisse rapide avec douchette ou caméra du téléphone",
        "Espèces, Orange Money, Wave, Moov, QR code PI-SPI",
        "Gestion du stock, alertes de rupture et de péremption, inventaire",
        "Plan 2D et 3D du magasin relié aux produits et au stock",
        "Recherche d'un produit sur le plan : meuble, étage du meuble et case",
        "Plusieurs caisses sur le Wi-Fi de la boutique, sans Internet",
        "Comptes clients, crédit plafonné, fidélité",
        "Dépenses, dettes aux fournisseurs et bénéfice net de la boutique",
        "Rôles, codes PIN, journal d'activité, sauvegardes chiffrées",
    ],
    "author": {"@id": ORG["@id"]},
    "publisher": {"@id": ORG["@id"]},
    "offers": [{
        "@type": "Offer", "name": f"Formule {nom}", "price": str(prix), "priceCurrency": "XOF",
        "description": f"{desc}, par mois", "url": f"{SITE}/tarifs/",
        "priceSpecification": {"@type": "UnitPriceSpecification", "price": str(prix), "priceCurrency": "XOF",
                               "unitText": "MONTH"},
    } for nom, prix, desc in PRIX],
}
VIDEO = {
    "@type": "VideoObject",
    "name": "Présentation de GestiMarket",
    "description": "La caisse, l'écran client, le plan 3D et la recherche d'un produit dans GestiMarket, en moins de 2 minutes.",
    "thumbnailUrl": f"{SITE}/video/presentation.jpg",
    "contentUrl": f"{SITE}/video/GestiMarket_presentation.mp4",
    "uploadDate": "2026-12-24T00:30:00Z",
    "duration": "PT1M46S",
    "inLanguage": "fr",
    "publisher": {"@id": ORG["@id"]},
}
SECONDES_3D = 98  # durée de la démo 3D en ligne (voix de Tony, avec les produits en 3D de la 0.43), mise à jour à chaque nouvelle version
DUREE_3D = f"{SECONDES_3D // 60} min {SECONDES_3D % 60:02d}"
VIDEO_3D = {
    "@type": "VideoObject",
    "name": "Démo du plan 3D de GestiMarket",
    "description": "Une supérette de démonstration : les produits en 3D dans les rayons, le plan généré à partir des "
                   "dimensions, le plan du bâtiment importé et mis à l'échelle, un produit rangé dans sa case, sa photo "
                   "transformée en article en 3D, le sucre retrouvé avec le chemin depuis l'entrée, puis la vente à la "
                   "caisse, le stock qui baisse et la vente sur le téléphone du gérant, par le Wi-Fi de la boutique.",
    "thumbnailUrl": f"{SITE}/video/demo-3d.jpg",
    "contentUrl": f"{SITE}/video/GestiMarket_demo_3D.mp4",
    "uploadDate": "2026-12-24T00:30:00Z",
    "duration": f"PT{SECONDES_3D // 60}M{SECONDES_3D % 60}S",
    "inLanguage": "fr",
    "publisher": {"@id": ORG["@id"]},
}


def fil_ld(fil):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": nom, "item": SITE + chemin}
        for i, (nom, chemin) in enumerate(fil)]}


# ───────────────────────────── gabarit ─────────────────────────────
MENU = [("/plan-3d/", "Plan 3D"), ("/tarifs/", "Tarifs"), ("/fonctionnement/", "Fonctionnement"), ("/videos/", "Vidéos"),
        ("/guides/", "Guides"), ("/faq/", "FAQ")]
SEGMENTS = [
    ("/logiciel-caisse-boutique/", "Petite boutique", "store"),
    ("/logiciel-superette-supermarche/", "Supérette et supermarché", "cart"),
    ("/logiciel-magasin-specialise/", "Magasin spécialisé", "tag"),
    ("/logiciel-gestion-depot/", "Dépôt et grossiste", "truck"),
    ("/logiciel-restaurant-patisserie/", "Restaurant et pâtisserie", "utensils"),
]


def entete(actif):
    courant = ' aria-current="page"'
    liens = "".join(f'<a href="{c}"{courant if actif.startswith(c) else ""}>{n}</a>' for c, n in MENU)
    return f"""<header class="top">
  <div class="wrap">
    <a class="brand" href="/"><img src="/assets/icon-192.png" alt="" width="40" height="40"><div><strong>GestiMarket</strong><span>par Eden Dev</span></div></a>
    <!--langues-->
    <nav aria-label="Menu principal">
      {liens}
      <a class="cta" href="/telecharger/">Télécharger</a>
    </nav>
  </div>
</header>"""


PIED = f"""<footer id="contact">
  <div class="wrap">
    <div class="cols">
      <div>
        <strong style="color:var(--ink)">Eden Dev</strong><br>
        WhatsApp et téléphone : <a href="https://wa.me/{WA_NUM}" rel="noopener">{TEL_LISIBLE}</a><br>
        E-mail : <a href="mailto:{EMAIL}">{EMAIL}</a><br>
        <a href="{WA_DEMO}" rel="noopener">Demander une démonstration</a><br>
        <a href="/essai/">Demander un essai gratuit</a><br>
        <a href="{YOUTUBE}" rel="noopener">Chaîne YouTube GestiMarket</a><br>
        <a href="/a-propos/">À propos d'Eden Dev</a>
      </div>
      <div>
        <strong style="color:var(--ink)">GestiMarket</strong><br>
        <a href="/plan-3d/">Plan 2D et 3D</a><br>
        <a href="/tarifs/">Tarifs</a><br>
        <a href="/fonctionnement/">Fonctionnement, sécurité, sauvegardes</a><br>
        <a href="/faq/">Questions fréquentes</a><br>
        <a href="/guides/">Guides pratiques</a><br>
        <a href="/videos/">Vidéos</a><br>
        <a href="/pays-et-paiements/">Pays et paiements</a><br>
        <a href="/assistant-ia/">Assistant IA (Claude, ChatGPT)</a><br>
        <a href="/telecharger/">Télécharger</a><br>
        <a href="{MANUEL}" rel="noopener">Manuel d'utilisation (PDF)</a>
      </div>
      <div>
        <strong style="color:var(--ink)">Pour votre commerce</strong><br>
        {"<br>".join(f'<a href="{c}">{n}</a>' for c, n, _ in SEGMENTS)}
      </div>
    </div>
    <p class="legal">GestiMarket est un logiciel d'Eden Dev (Mali). Les captures viennent de la vraie application, avec une boutique de démonstration.
      · <a href="/confidentialite/">Données personnelles</a> · <a href="/conditions/">Conditions d'utilisation</a></p>
  </div>
</footer>"""


PAGES = []  # (chemin, priorité) pour le sitemap


def ecrire(chemin, titre, description, corps, *, partage="partage-accueil.jpg", ld=(), fil=None,
           priorite="0.8", titre_og=None, type_og="website", lang="fr", versions=None, tete=""):
    """versions : {"fr": "/chemin/", "en": "/en/chemin/"} pour une page anglaise écrite ici à la main : l'en-tête et le
    pied sont ceux de la page française, traduits ensuite par langues.py (menu de langue et hreflang aussi)."""
    url = SITE + chemin
    graph = [ORG, WEBSITE, *ld]
    if fil:
        graph.append(fil_ld(fil))
    donnees = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    donnees = donnees.replace("</", "<\\/")
    miettes = ""
    if fil and len(fil) > 1:
        morceaux = [f'<a href="{c}">{html.escape(n)}</a>' for n, c in fil[:-1]] + [html.escape(fil[-1][0])]
        etiquette = "Breadcrumb" if lang == "en" else "Fil d\'Ariane"
        miettes = f'<nav class="crumbs wrap" aria-label="{etiquette}">{" › ".join(morceaux)}</nav>'
    autres = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{c}">\n' for l, c in (versions or {}).items())
    page = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titre)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="robots" content="max-image-preview:large">
<link rel="canonical" href="{url}">
{autres}<meta property="og:type" content="{type_og}">
<meta property="og:site_name" content="GestiMarket">
<meta property="og:locale" content="{"en_US" if lang == "en" else "fr_FR"}">
<meta property="og:title" content="{html.escape(titre_og or titre)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="{SITE}/assets/img/{partage}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0f6b3f">
<link rel="icon" href="/assets/favicon.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css">
{tete}<script type="application/ld+json">
{donnees}
</script>
</head>
<body>
{entete((versions or {}).get("fr", chemin))}
{miettes}
<main>
{corps}
</main>
{PIED}
</body>
</html>
"""
    dossier = os.path.join(RACINE, chemin.strip("/"))
    os.makedirs(dossier, exist_ok=True)
    with open(os.path.join(dossier, "index.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    PAGES.append((chemin, priorite))


ACCUEIL = ("Accueil", "/")
# Captures de « L'argent de la boutique » (0.48) : vrai logiciel, boutique d'exemple (e2e/captures-argent.mjs).
DIM_BENEFICE, DIM_DEPENSES, DIM_FOURNISSEUR = (1400, 955), (1400, 1120), (1400, 1046)

# ───────────────────────────── accueil ─────────────────────────────
ecrire("/", "GestiMarket : logiciel de caisse, de stock et plan 3D du magasin · Eden Dev",
       "GestiMarket, le logiciel de caisse et de gestion de stock d'Eden Dev, avec le plan 2D/3D de votre magasin. "
       "Boutiques, supérettes, supermarchés, grossistes. PC Windows et Android, même sans Internet.",
       titre_og="GestiMarket : votre boutique. En 3D. Sous contrôle.",
       priorite="1.0", ld=[APP, VIDEO], corps=f"""
<section class="hero">
  <div class="wrap">
    <div>
      <h1>Votre boutique. En 3D. Sous contrôle.</h1>
      <p class="lead">GestiMarket est le logiciel de caisse, de stock et de plan 3D du magasin. Vendez vite, suivez votre stock et retrouvez chaque produit dans vos rayons, sur PC Windows, téléphones et tablettes Android, même sans Internet.</p>
      <div class="btns">
        <a class="btn btn-primary" href="{WA_DEMO}" rel="noopener">{ico("chat")}Demander une démonstration</a>
        <a class="btn btn-outline" href="#fonctions">Découvrir les fonctionnalités</a>
      </div>
      <p class="alt"><a href="/telecharger/">Télécharger GestiMarket</a> · 14 jours d'essai gratuit</p>
      <p class="note">Windows 10 ou 11 · Android 7 et plus récent · Français et anglais</p>
    </div>
    {capture("plan-3d-magasin.jpg", "Plan 3D d'une supérette dans GestiMarket : rayons, frigos, rack de réserve et caisse", "Vraie capture de GestiMarket : le plan 3D d'une supérette de démonstration.", 945, 865, "eager")}
  </div>
</section>

<section class="block">
  <div class="wrap">
    <h2>Plus qu'une caisse : votre magasin, ses produits et ses rayons au même endroit</h2>
    <p class="sub">Les ventes, le stock, l'équipe et l'espace de la boutique, dans un seul logiciel.</p>
    <div class="grid">
      {carte("map", "Le plan 2D et 3D", "Dessinez la boutique ou partez du plan du bâtiment. Chaque meuble connaît ses produits, leur stock et leurs ventes.", "/plan-3d/")}
      {carte("search", "« Où est ce produit ? »", "Tapez un nom ou scannez un code : GestiMarket montre le meuble, l'étage du meuble et la case.", "/plan-3d/#retrouver")}
      {carte("wifi", "Dans la boutique, sans Internet", "PC, téléphones et tablettes travaillent ensemble sur le Wi-Fi de la boutique. Vos données sont gardées chez vous.", "/fonctionnement/")}
      {carte("devices", "PC, téléphone, tablette, TV", "La caisse sur le PC ou le téléphone, l'écran client sur une TV Android, le propriétaire sur son téléphone.", "/fonctionnement/#appareils")}
    </div>
  </div>
</section>

<section class="block band">
  <div class="wrap split">
    <div>
      <h2>Retrouvez un produit en une seconde</h2>
      <p class="sub">Un nouvel employé, un client pressé, un produit rangé en réserve : la recherche le montre sur le plan.</p>
      {coches(["<strong>Dessus</strong> : le meuble clignote sur le plan.",
               "<strong>3D et chemin</strong> : la boutique en 3D, avec le chemin depuis l'entrée.",
               "<strong>Visite</strong> : la caméra marche jusqu'au meuble, puis montre l'étage et la case.",
               "Par le nom, la marque ou le code-barres, au clavier (Ctrl + K) ou à la caméra."])}
      <a class="btn btn-green" href="/plan-3d/">Voir le plan 2D et 3D</a>
    </div>
    {capture("localiser-produit.jpg", "Recherche « Riz » dans GestiMarket : le rack de réserve est surligné en 3D, avec l'étage E3 et la case C1", "Recherche « Riz » : rack de réserve RK1, étage E3, case C1.", 1400, 912)}
  </div>
</section>

<section class="block" id="fonctions">
  <div class="wrap">
    <h2>Toutes les fonctions pour tenir la boutique</h2>
    <p class="sub">Pour boutiques de quartier, supérettes, supermarchés, grossistes, pharmacies, quincailleries et 22 types de commerce.</p>
    <div class="grid">
      {carte("scan", "Caisse rapide", "Scannez à la douchette ou à la caméra du téléphone : le total se calcule tout seul. Ticket, écran client, tickets en attente.")}
      {carte("box", "Stock toujours juste", "Chaque vente décompte le stock. Alertes de stock bas et de péremption, vente au carton ou à l'unité, import depuis Excel.")}
      {carte("card", "Espèces et mobile money", "Espèces avec monnaie rendue, Orange Money, Wave, Moov, QR code PI-SPI, ou plusieurs moyens pour une même vente.")}
      {carte("users", "Clients, crédit et fidélité", "Compte client avec avance ou dette plafonnée, carte de fidélité et bonus, prix de gros pour les grossistes.")}
      {carte("wifi", "Plusieurs caisses, sans Internet", "PC, tablettes et téléphones travaillent ensemble sur le Wi-Fi de la boutique. Les ventes continuent quand Internet est coupé.")}
      {carte("map", "Votre boutique en 2D et en 3D", "Dessinez vos rayons, retrouvez un produit en une seconde, voyez le stock et les ventes de chaque meuble.")}
      {carte("chart", "Comptes clairs", "Ventes, marge, dépenses, dettes, bénéfice du mois, rapports X et Z : vous savez à tout moment où en est la boutique.")}
      {carte("shield", "Sûr", "Chaque employé a son identifiant et son PIN, remises et retours validés par un responsable, sauvegardes protégées.")}
    </div>
  </div>
</section>

<section class="block band" id="benefice">
  <div class="wrap split">
    <div>
      <h2>Ce qu'il vous reste vraiment</h2>
      <p class="sub">Vendre beaucoup ne suffit pas. GestiMarket retire le prix des marchandises, les pertes et les dépenses, et vous montre le bénéfice du mois.</p>
      {coches(["<strong>Dépenses</strong> : loyer, salaires, électricité, transport… avec la photo du reçu. Un loyer payé trois mois d'avance est réparti sur trois mois.",
               "<strong>Dettes aux fournisseurs</strong> : ce qui est payé, ce qui reste et la date à payer. Le tableau de bord vous prévient.",
               "<strong>Bénéfice net</strong> par mois ou par année, à imprimer ou à exporter vers Excel. Un encadré dit ce qui manque pour que le chiffre soit juste.",
               "<strong>Privé</strong> : seul l'administrateur voit les salaires et le bénéfice."])}
      <p>Compris dans STARTER, PRO et BUSINESS. <a href="/tarifs/">Voir les tarifs</a></p>
      <p class="muted">Ces chiffres aident à gérer la boutique. Ils ne remplacent pas la comptabilité demandée par les impôts.</p>
    </div>
    {capture("benefice.jpg", "Rapport de bénéfice dans GestiMarket : bénéfice net du mois, marge brute, dépenses et détail du calcul", "Le bénéfice du mois et son calcul, avec une boutique d'exemple.", *DIM_BENEFICE)}
  </div>
</section>

<section class="block">
  <div class="wrap">
    <h2>GestiMarket en images</h2>
    <p class="sub">De vraies captures de l'application, avec une boutique de démonstration.</p>
    <div class="gallery">
      <figure><img src="/assets/img/caisse.jpg" alt="Écran de caisse de GestiMarket : vignettes des produits, ticket et bouton Encaisser" width="1400" height="788" loading="lazy" decoding="async"><figcaption>La caisse : vignettes, ticket en cours, encaissement.</figcaption></figure>
      <figure><img src="/assets/img/ecran-client.jpg" alt="Écran client de GestiMarket : articles scannés et total à payer" width="1400" height="788" loading="lazy" decoding="async"><figcaption>L'écran client, sur une TV Android ou un second écran.</figcaption></figure>
      <figure><img src="/assets/img/produits-emplacements.jpg" alt="Liste des produits avec leur emplacement dans la boutique, leur marge et leur stock" width="1400" height="995" loading="lazy" decoding="async"><figcaption>Les produits, avec leur emplacement, leur marge et leur stock.</figcaption></figure>
    </div>
    <div class="phones" style="margin-top:16px">
      <figure><img src="/assets/img/telephone-tableau.jpg" alt="Tableau de bord sur téléphone Android : chiffre d'affaires et ventes du jour" width="540" height="1169" loading="lazy" decoding="async"><figcaption>Tableau de bord</figcaption></figure>
      <figure><img src="/assets/img/telephone-stock.jpg" alt="Stock et inventaire sur téléphone Android : valeur du stock et alertes" width="540" height="1169" loading="lazy" decoding="async"><figcaption>Stock et alertes</figcaption></figure>
      <figure><img src="/assets/img/telephone-reseau.jpg" alt="Téléphone relié au serveur de la boutique par le réseau local" width="540" height="1169" loading="lazy" decoding="async"><figcaption>Relié au serveur, en Wi-Fi</figcaption></figure>
    </div>
  </div>
</section>

<section class="block band">
  <div class="wrap">
    <h2>Pour votre commerce</h2>
    <p class="sub">GestiMarket s'adapte à la taille et au métier de la boutique.</p>
    <div class="grid">
      {carte("store", "Petite boutique", "Une caisse simple sur un téléphone ou un PC, le suivi des ventes, du stock, des dépenses et du bénéfice.", SEGMENTS[0][0])}
      {carte("cart", "Supérette et supermarché", "Plusieurs caisses, l'écran client, les rayons sur le plan, la localisation des produits et l'inventaire.", SEGMENTS[1][0])}
      {carte("tag", "Magasin spécialisé", "Recherche rapide, références, couleurs et tailles, emplacements en rayon et en réserve.", SEGMENTS[2][0])}
      {carte("truck", "Dépôt et grossiste", "Racks et palettes sur le plan, réceptions, comptes des fournisseurs, inventaire et prix de gros.", SEGMENTS[3][0])}
      {carte("utensils", "Restaurant et pâtisserie", "Commandes à l'avance avec acompte, fiche de préparation, plan de la salle avec ses tables et ses couverts.", SEGMENTS[4][0])}
    </div>
    <h2 style="margin-top:34px">Guides pratiques</h2>
    <p class="sub">Des conseils pour tenir la boutique, avec ou sans logiciel.</p>
    <div class="grid">
      {"".join(carte(g["icone"], g["h1"].split(" : ")[0], g["court"], f'/guides/{g["slug"]}/') for g in GUIDES[:4])}
    </div>
    <p style="margin-top:14px"><a href="/guides/">Tous les guides</a></p>
  </div>
</section>

<section class="block" id="video">
  <div class="wrap split">
    <div>
      <h2>La présentation en vidéo</h2>
      <p class="sub">La caisse, l'écran client, le plan 3D et la recherche d'un produit, en moins de 2 minutes.</p>
      <p><a class="btn btn-light" href="/videos/">Toutes les vidéos</a> <a class="btn btn-light" href="/tarifs/">Voir les tarifs</a></p>
    </div>
    <div class="video">
      <video src="/video/GestiMarket_presentation.mp4" poster="/video/presentation.jpg" controls preload="none" playsinline></video>
    </div>
  </div>
</section>

<section class="block band">
  <div class="wrap">
    <h2>Simple à payer, simple à essayer</h2>
    <div class="prices">
      {"".join(f'<div class="price{" best" if nom == "PRO" else ""}"><h3>{nom}</h3><div class="amount">{fcfa(prix)} <small>/ mois</small></div><p class="muted" style="margin:0">{desc}.</p></div>' for nom, prix, desc in PRIX)}
    </div>
    <p style="margin-top:16px">Téléchargement gratuit, <strong>14 jours d'essai</strong> de la formule PRO, sans frais de mise en place. <a href="/tarifs/">Tous les détails des formules</a>.</p>
  </div>
</section>

<section class="block">
  <div class="wrap">
    <h2>Installer GestiMarket</h2>
    <p class="sub">Le logiciel et l'application viennent d'Eden Dev, signés par Eden Dev.</p>
    <div class="dl">
      {carte("devices", "PC Windows", "Le poste principal de la boutique. Windows 10 ou 11 (64 bits), sans droits d'administrateur, ou en version portable.")}
      {carte("phone", "Téléphones, tablettes et TV Android", "Caisse mobile, serveur de la boutique sans PC, ou écran client sur la TV. Android 7 et plus récent.")}
    </div>
    <p style="margin-top:18px"><a class="btn btn-green" href="/telecharger/">Voir les téléchargements</a></p>
  </div>
</section>
<!-- « Ils utilisent GestiMarket » : à ajouter seulement avec l'accord écrit de vraies boutiques pilotes (nom, photo, citation). -->
{bandeau_demo()}""")

# ───────────────────────────── plan 2D / 3D ─────────────────────────────
ecrire("/plan-3d/", "Plan 2D et 3D du magasin et localisation des produits · GestiMarket",
       "Dessinez votre boutique en 2D et en 3D, reliez chaque produit à son meuble, son étage et sa case, "
       "et retrouvez-le en une seconde. Stock et ventes affichés sur le plan. GestiMarket par Eden Dev.",
       partage="partage-plan-3d.jpg", fil=[ACCUEIL, ("Plan 2D et 3D", "/plan-3d/")], ld=[APP, VIDEO_3D], corps=f"""
<div class="wrap page-head">
  <h1>Le plan 2D et 3D de votre boutique</h1>
  <p>Dans GestiMarket, le plan n'est pas un simple dessin : chaque meuble connaît ses produits, leur stock et leurs ventes.</p>
</div>

<section class="block band" id="demo">
  <div class="wrap split">
    <div>
      <h2>La démo en vidéo</h2>
      <p class="sub">Une supérette de démonstration, en {DUREE_3D} :</p>
      {coches(["les produits en 3D dans les rayons, à la bonne taille et avec leur prix ;",
               "le plan proposé à partir des dimensions de la salle ;",
               "le plan du bâtiment importé (photo ou PDF) et mis à l'échelle avec une mesure connue ;",
               "un meuble ajouté puis glissé à sa place ;",
               "un produit rangé dans sa case, et sa photo transformée en article en 3D ;",
               "le sucre retrouvé en 3D, avec le chemin depuis l'entrée, puis l'article qui sort de l'étagère ;",
               "la vente à la caisse, le stock qui baisse, et la vente déjà sur le téléphone du gérant, par le Wi-Fi de la boutique."])}
      <p><a href="/videos/">Toutes les vidéos de GestiMarket</a></p>
    </div>
    <div class="video">
      <video src="/video/GestiMarket_demo_3D.mp4" poster="/video/demo-3d.jpg" controls preload="none" playsinline></video>
    </div>
  </div>
</section>

<section class="block">
  <div class="wrap split">
    <div>
      <h2>1. Créer le plan, de trois façons</h2>
      {coches(["<strong>Dessiner librement</strong> : posez les meubles à leurs dimensions, sur un ou plusieurs niveaux (rez-de-chaussée, étage, réserve).",
               "<strong>Partir du plan du bâtiment</strong> : mettez la photo ou le PDF du plan en fond, puis placez les meubles par-dessus.",
               "<strong>Générer un plan</strong> : indiquez les dimensions de la salle, la hauteur sous plafond et le côté de l'entrée. GestiMarket propose une disposition complète (rayons, caisse, réserve si vous voulez), avec un aperçu avant de valider."])}
      <p class="muted">Pendant la modification du plan, chaque geste peut être annulé ou rétabli.</p>
    </div>
    {capture("plan-3d-magasin.jpg", "Plan 3D d'une supérette dans GestiMarket", "Une supérette de démonstration en 3D.", 945, 865)}
  </div>
</section>

<section class="block band">
  <div class="wrap">
    <h2>2. Les meubles de votre boutique</h2>
    <p class="sub">Gondoles, étagères, frigos, congélateurs, vitrines, présentoirs, portants, bacs vrac, racks et palettes de réserve, caisses, comptoirs, murs, portes et escaliers. Il vous manque un meuble ? Créez le vôtre (ex. « Étagère à épices ») avec ses dimensions, ses étages et ses cases.</p>
  </div>
</section>

<section class="block">
  <div class="wrap split rev">
    <div>
      <h2>3. Relier les produits à leur place</h2>
      {coches(["Chaque produit est rangé dans un meuble, à un <strong>étage du meuble</strong> et dans une <strong>case</strong>.",
               "Un produit peut avoir plusieurs places (rayon et réserve, par exemple), dont une principale.",
               "La liste des produits montre l'emplacement de chacun, et les produits encore « non rangés ».",
               "Le stock reste celui du produit : ranger ou déplacer un produit ne change pas les quantités."])}
    </div>
    {capture("produits-emplacements.jpg", "Liste des produits avec la colonne Emplacement (ex. FR4·É3) et le stock", "La colonne « Emplacement » de la liste des produits.", 1400, 995)}
  </div>
</section>

<section class="block band" id="retrouver">
  <div class="wrap split">
    <div>
      <h2>4. Retrouver un produit</h2>
      <p>Ouvrez <strong>Localiser un produit</strong> (ou Ctrl + K), tapez le nom ou scannez le code-barres :</p>
      {coches(["<strong>Dessus</strong> : le meuble clignote sur le plan vu de dessus.",
               "<strong>3D et chemin</strong> : la boutique en 3D, avec le chemin depuis l'entrée.",
               "<strong>Visite</strong> : la caméra part de l'entrée, à hauteur d'homme, et marche toute seule jusqu'au meuble, puis montre l'étage et la case. Pause, vitesse ×2, plein écran sur téléphone."])}
    </div>
    {capture("localiser-produit.jpg", "Recherche « Riz » : le rack de réserve RK1 surligné en 3D, étage E3, case C1", "Recherche « Riz » : rack RK1, étage E3, case C1.", 1400, 912)}
  </div>
</section>

<section class="block">
  <div class="wrap prose">
    <h2>5. Le stock et les ventes sur le plan</h2>
    <p>Le plan peut se colorer selon <strong>l'état du stock</strong> (rupture, stock bas, bientôt périmé) ou selon <strong>les ventes</strong> de chaque meuble : vous voyez d'un coup d'œil les rayons à remplir et ceux qui vendent le plus.</p>

    <h2 id="precision">6. La précision de la localisation</h2>
    <p>GestiMarket indique où se trouve un produit à quatre niveaux. Il ne donne pas de position au centimètre.</p>
    <div class="tablewrap"><table class="t">
      <tr><th>Niveau</th><th>Exemple</th></tr>
      <tr><td>Niveau du bâtiment</td><td>Rez-de-chaussée, étage, réserve</td></tr>
      <tr><td>Meuble, avec son code</td><td>Rack de réserve RK1, frigo FR4, gondole GO2</td></tr>
      <tr><td>Étage du meuble</td><td>E1 (en bas), E2, E3…</td></tr>
      <tr><td>Case de l'étage</td><td>C1, C2, C3…</td></tr>
    </table></div>

    <h2 id="securite-plan">7. Changer le plan ne fait rien perdre</h2>
    {coches(["Déplacer un meuble ne change ni le stock, ni les ventes, ni l'historique.",
             "Supprimer un meuble qui contient des produits demande le code PIN d'un responsable. Les produits passent à une autre de leurs places, ou deviennent « non rangés » : leur stock et leurs ventes restent.",
             "Chaque modification est notée dans le journal d'activité (qui, quoi, quand)."])}

    <h2>8. Sur les ordinateurs et téléphones modestes</h2>
    <p>La 3D a deux qualités : <strong>Simple</strong> (légère, choisie d'office sur téléphone) et <strong>Réaliste</strong>. La caisse et le stock n'ont pas besoin de la 3D : le plan est un plus, jamais une obligation.</p>
  </div>
</section>
{bandeau_demo("Voir le plan 3D avec vos rayons", "Eden Dev dessine avec vous le plan de votre boutique pendant la démonstration.")}""")

# ───────────────────────────── tarifs ─────────────────────────────
cartes_prix = []
for nom, prix, items, best in [
    ("STARTER", 5000, ["1 poste : un PC ou un téléphone", "Caisse, stock, clients, rapports", "Dépenses, dettes aux fournisseurs, bénéfice", "Plan 2D et 3D, recherche des produits", "Sans Internet"], False),
    ("PRO", 18000, ["3 postes : PC, téléphones, tablettes", "Serveur de la boutique (PC ou téléphone), réseau local", "Écran client sur TV Android", "Adresse Internet de la boutique et espace propriétaire", "Votre logo, client fidèle (étoiles et bonus)"], True),
    ("BUSINESS", 50000, ["10 postes", "Toutes les fonctions de PRO", "Pour les grandes surfaces et les boutiques à plusieurs caisses"], False),
]:
    cartes_prix.append(
        f'<div class="price{" best" if best else ""}">' + ('<span class="tag">Pour plusieurs appareils</span>' if best else "")
        + f'<h3>{nom}</h3><div class="amount">{fcfa(prix)} <small>/ mois</small></div>'
        + "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul></div>")

TARIF_ASSISTANT = f"""<h2 id="assistant">Assistant boutique</h2>
    <p>Dans GestiMarket, l'assistant prépare un panier, des fiches produits d'après leurs photos, une réception d'après la photo d'une facture, une étagère ou le plan de la boutique. Vous vérifiez et vous validez. Il est facultatif, et il lui faut Internet.</p>
    <div class="tablewrap"><table class="t">
      <tr><th>Demande</th><th>Crédits</th></tr>
      <tr><td>Une question ou un panier</td><td>1</td></tr>
      <tr><td>Des produits ou une étagère en photo</td><td>4</td></tr>
      <tr><td>Une facture en photo ou le plan de la boutique</td><td>8</td></tr>
    </table></div>
    {coches(["<strong>Inclus chaque mois</strong> : 100 crédits avec PRO, 400 avec BUSINESS. Pendant l'essai gratuit : 20 crédits, une seule fois.",
             "<strong>Recharges</strong> : 40 crédits pour 1 000 FCFA, 110 pour 2 500 FCFA, 240 pour 5 000 FCFA, valables 12 mois.",
             "<strong>Une demande ratée ne coûte rien.</strong>"])}
"""
ecrire("/tarifs/", "Tarifs GestiMarket : STARTER 5 000, PRO 18 000, BUSINESS 50 000 FCFA par mois",
       "Prix de GestiMarket, logiciel de caisse et de stock : STARTER 5 000 FCFA, PRO 18 000 FCFA, BUSINESS 50 000 FCFA "
       "par mois. 14 jours d'essai gratuit, téléchargement gratuit, sans frais de mise en place.",
       partage="partage-tarifs.jpg", fil=[ACCUEIL, ("Tarifs", "/tarifs/")], ld=[APP], corps=f"""
<div class="wrap page-head">
  <h1>Tarifs</h1>
  <p>Prix par mois, en francs CFA. Le téléchargement est gratuit et chaque nouvelle installation commence par 14 jours d'essai de la formule PRO.</p>
</div>
<section class="block">
  <div class="wrap">
    <div class="prices">{"".join(cartes_prix)}</div>

    <div class="prose">
    <h2>Bon à savoir</h2>
    {coches(["<strong>Essai gratuit de 14 jours</strong> (formule PRO, 3 postes), même sans Internet et sans créer de compte.",
             "<strong>Dépenses, dettes aux fournisseurs et bénéfice</strong> : compris dans STARTER, PRO et BUSINESS.",
             "<strong>Aucuns frais de mise en place</strong> : vous installez GestiMarket vous-même, et Eden Dev vous aide sur WhatsApp.",
             "<strong>Un poste = un appareil connecté</strong> (PC, téléphone ou tablette). Un appareil éteint libère sa place au bout de 3 minutes.",
             "<strong>Fin d'abonnement</strong> : rappels 7, 3 et 1 jours avant. Ensuite GestiMarket passe en lecture seule : vos données restent consultables, rien n'est perdu, les ventes reprennent dès le paiement.",
             "<strong>Formule FREE</strong> : consultation seulement, sans vente ni modification (par exemple à la fin d'un abonnement)."])}

    <h2>Payer l'abonnement</h2>
    <p>Directement dans GestiMarket (Abonnement et licence) :</p>
    {coches(["<strong>Carte de bon</strong> achetée chez un revendeur : l'abonnement est activé tout de suite.",
             "<strong>Orange Money</strong> : au code marchand ou par QR code.",
             "<strong>PI-SPI (BCEAO)</strong> : depuis l'application de n'importe quelle banque ou portefeuille de l'UEMOA."])}
    <p class="muted">La licence est ensuite vérifiée sur le poste, sans Internet.</p>

    {TARIF_ASSISTANT if ASSISTANT_OUVERT else ""}
    <h2>Quelle formule choisir ?</h2>
    <div class="tablewrap"><table class="t">
      <tr><th>Votre boutique</th><th>Formule</th></tr>
      <tr><td>Un seul appareil (un PC ou un téléphone)</td><td>STARTER</td></tr>
      <tr><td>Une caisse et un écran client, ou 2 à 3 appareils</td><td>PRO</td></tr>
      <tr><td>Le propriétaire veut suivre la boutique de loin</td><td>PRO</td></tr>
      <tr><td>Plus de 3 caisses ou postes</td><td>BUSINESS</td></tr>
    </table></div>
    </div>
  </div>
</section>
{bandeau_demo("Une question sur les formules ?", "Écrivez à Eden Dev sur WhatsApp : nous vous conseillons la formule adaptée à votre boutique.")}""")

# ───────────────────────────── fonctionnement ─────────────────────────────
SCHEMA = """<svg viewBox="0 0 760 380" role="img" aria-labelledby="schema-titre">
  <title id="schema-titre">Réseau local de la boutique : le serveur garde les données, les autres appareils s'y relient par le Wi-Fi ; Internet est facultatif.</title>
  <g stroke="#0f6b3f" stroke-width="3" fill="none">
    <line x1="380" y1="205" x2="150" y2="90"/><line x1="380" y1="205" x2="150" y2="320"/>
    <line x1="380" y1="205" x2="610" y2="90"/><line x1="380" y1="205" x2="610" y2="320"/>
  </g>
  <line x1="380" y1="165" x2="380" y2="86" stroke="#c76f00" stroke-width="3" stroke-dasharray="8 7"/>
  <g font-family="Segoe UI, Roboto, Arial, sans-serif" text-anchor="middle">
    <rect x="270" y="6" width="220" height="80" rx="16" fill="#fff3e0" stroke="#c76f00" stroke-width="2"/>
    <text x="380" y="32" font-size="15" font-weight="700" fill="#6f4500">Internet (facultatif)</text>
    <text x="380" y="53" font-size="12.5" fill="#6f4500">compte, abonnement,</text>
    <text x="380" y="71" font-size="12.5" fill="#6f4500">accès à distance, mises à jour</text>
    <rect x="270" y="165" width="220" height="84" rx="16" fill="#0f6b3f"/>
    <text x="380" y="195" font-size="16" font-weight="700" fill="#fff">Serveur de la boutique</text>
    <text x="380" y="216" font-size="13" fill="#e8f4ec">PC, tablette ou téléphone</text>
    <text x="380" y="235" font-size="13" fill="#e8f4ec">garde les données</text>
    <rect x="270" y="262" width="220" height="30" rx="15" fill="#e8f4ec"/>
    <text x="380" y="282" font-size="12.5" fill="#0a4a2c">Wi-Fi ou partage de connexion</text>
    <g fill="#fff" stroke="#dde6e0" stroke-width="2">
      <rect x="40" y="58" width="220" height="64" rx="14"/><rect x="40" y="288" width="220" height="64" rx="14"/>
      <rect x="500" y="58" width="220" height="64" rx="14" transform="translate(0 0)"/><rect x="500" y="288" width="220" height="64" rx="14"/>
    </g>
    <text x="150" y="85" font-size="15" font-weight="700" fill="#1b2a22">Caisse 2</text>
    <text x="150" y="106" font-size="13" fill="#5d6b63">PC Windows</text>
    <text x="150" y="315" font-size="15" font-weight="700" fill="#1b2a22">Caisse mobile</text>
    <text x="150" y="336" font-size="13" fill="#5d6b63">téléphone ou tablette Android</text>
    <text x="610" y="85" font-size="15" font-weight="700" fill="#1b2a22">Écran client</text>
    <text x="610" y="106" font-size="13" fill="#5d6b63">TV Android</text>
    <text x="610" y="315" font-size="15" font-weight="700" fill="#1b2a22">iPhone, iPad</text>
    <text x="610" y="336" font-size="13" fill="#5d6b63">par Safari</text>
  </g>
</svg>"""

ecrire("/fonctionnement/", "Comment fonctionne GestiMarket : sans Internet, réseau local, sécurité, sauvegardes",
       "Appareils compatibles, boutique avec ou sans PC, plusieurs caisses sur le Wi-Fi sans Internet, ce qui marche "
       "hors ligne, rôles et codes PIN, sauvegardes chiffrées et restauration. GestiMarket par Eden Dev.",
       partage="partage-fonctionnement.jpg", fil=[ACCUEIL, ("Fonctionnement", "/fonctionnement/")], corps=f"""
<div class="wrap page-head">
  <h1>Comment fonctionne GestiMarket</h1>
  <p>Les appareils, le réseau de la boutique, ce qui marche sans Internet, la sécurité et les sauvegardes.</p>
</div>

<section class="block" id="appareils">
  <div class="wrap prose">
    <h2>Appareils compatibles</h2>
    <div class="tablewrap"><table class="t">
      <tr><th>Appareil</th><th>Version</th><th>Rôle possible</th></tr>
      <tr><td>PC Windows</td><td>Windows 10 ou 11, 64 bits. Installation sans droits d'administrateur, ou version portable (clé USB).</td><td>Poste unique, serveur de la boutique, caisse</td></tr>
      <tr><td>Téléphone ou tablette Android</td><td>Android 7 et plus récent</td><td>Boutique sur le téléphone, serveur de la boutique, caisse, espace propriétaire</td></tr>
      <tr><td>TV Android</td><td>La même application</td><td>Écran client de la caisse</td></tr>
      <tr><td>iPhone, iPad</td><td>Safari (pas d'application iPhone pour l'instant)</td><td>Caisse ou consultation, relié au serveur de la boutique</td></tr>
    </table></div>
    <h3>Matériel de caisse</h3>
    {coches(["<strong>Lecteur de codes-barres</strong> (douchette) ou caméra du téléphone.",
             "<strong>Imprimante de tickets</strong> sur le PC : ticket imprimé tout seul après la vente si vous le voulez.",
             "<strong>Tiroir-caisse</strong> branché sur l'imprimante : il s'ouvre quand des espèces sont encaissées (au choix).",
             "<strong>TV Android</strong> comme écran client : articles, total, QR code Orange Money et promotions."])}
    <p class="muted">Vieux téléphone ou boîtier TV : mettez à jour « Android System WebView » et « Google Chrome » dans le Play Store.</p>
  </div>
</section>

<section class="block band" id="installations">
  <div class="wrap prose">
    <h2>Avec ou sans ordinateur</h2>
    <div class="tablewrap"><table class="t">
      <tr><th>Situation</th><th>Serveur (garde les données)</th><th>Autres appareils</th><th>Internet</th></tr>
      <tr><td>Un seul téléphone</td><td>Le téléphone</td><td>—</td><td>Non</td></tr>
      <tr><td>Téléphone + TV (écran client)</td><td>Le téléphone, avec son partage de connexion</td><td>TV Android</td><td>Non</td></tr>
      <tr><td>Téléphone + plusieurs caisses</td><td>Le téléphone</td><td>Téléphones, tablettes, TV, iPhone</td><td>Non</td></tr>
      <tr><td>PC serveur dans la boutique</td><td>Le PC</td><td>PC, téléphones, tablettes, TV, iPhone, par le Wi-Fi</td><td>Non</td></tr>
      <tr><td>Le propriétaire regarde de loin</td><td>PC avec son adresse Internet</td><td>Espace propriétaire, Safari</td><td>Oui</td></tr>
    </table></div>
    <p class="muted">Relier d'autres appareils demande la formule PRO (3 postes) ou BUSINESS (10 postes).</p>
  </div>
</section>

<section class="block" id="reseau">
  <div class="wrap">
    <h2>Le réseau local de la boutique</h2>
    <p class="sub">Un appareil est le <strong>serveur de la boutique</strong> : il garde les données. Les autres travaillent dessus, en direct, par le Wi-Fi de la boutique ou par le partage de connexion d'un téléphone (sans forfait Internet).</p>
    <div class="diagram">{SCHEMA}</div>
    <p class="muted" style="margin-top:12px">Un nouvel appareil trouve la boutique tout seul ; sinon, il scanne le QR code affiché sur le serveur.</p>
  </div>
</section>

<section class="block band" id="hors-ligne">
  <div class="wrap">
    <h2>Sans Internet : ce qui marche, ce qui attend</h2>
    <div class="grid" style="grid-template-columns:repeat(auto-fit,minmax(300px,1fr))">
      <div class="card"><h3><span class="ico">{ico("wifi")}</span>Marche sans Internet</h3>
        {coches(["Ventes, tickets, retours, sessions de caisse", "Stock, réceptions, inventaire, alertes", "Clients, crédit, fidélité", "Plan 2D et 3D, recherche des produits", "Rapports et tableau de bord", "Dépenses, dettes aux fournisseurs, bénéfice", "Plusieurs caisses sur le Wi-Fi de la boutique", "Sauvegarde automatique chaque jour", "Vérification de la licence"])}</div>
      <div class="card"><h3><span class="ico">{ico("chat")}</span>Demande Internet</h3>
        {coches(["Créer le compte de la boutique (possible plus tard)", "Payer ou prolonger l'abonnement", "Suivre la boutique de loin (PRO et BUSINESS)", "Recevoir les mises à jour", "Envoyer une copie de sauvegarde vers Google Drive ou WhatsApp"])}</div>
    </div>
    <div class="prose" style="margin-top:18px">
      <h3>Et quand le réseau revient ?</h3>
      <p>Dans la boutique, il n'y a rien à « synchroniser » : tous les appareils travaillent sur la même base, celle du serveur, en temps réel. Il n'y a donc pas de conflit entre deux caisses. Si un appareil perd le Wi-Fi, il affiche « Serveur injoignable » et reprend dès que le Wi-Fi revient. Une vente déjà enregistrée n'est jamais comptée deux fois.</p>
    </div>
  </div>
</section>

<section class="block" id="securite">
  <div class="wrap prose">
    <h2>Sécurité</h2>
    <div class="tablewrap"><table class="t">
      <tr><th>Rôle</th><th>Peut</th></tr>
      <tr><td>Administrateur</td><td>Tout : paramètres, personnel, rapports, salaires, bénéfice, abonnement</td></tr>
      <tr><td>Gestionnaire</td><td>Caisse, produits, stock, achats, fournisseurs, dépenses (les salaires restent cachés), plan, clients, valider les remises et les retours</td></tr>
      <tr><td>Caissier</td><td>Caisse, ses ventes, clients, retours (selon les réglages)</td></tr>
    </table></div>
    {coches(["Chaque employé a son identifiant et son <strong>code PIN</strong>.",
             "Remises, annulations, retours et changements de paramètres sont confirmés par un code PIN.",
             "Le <strong>journal d'activité</strong> note chaque action importante : qui, quoi, quand.",
             "Un appareil qui se connecte depuis Internet doit d'abord être autorisé par l'administrateur.",
             "Les mises à jour sont signées par Eden Dev et vérifiées avant d'être installées.",
             "Les pannes du programme sont envoyées à Eden Dev sans aucune donnée commerciale (désactivable)."])}
  </div>
</section>

<section class="block band" id="sauvegardes">
  <div class="wrap prose">
    <h2>Sauvegardes et restauration</h2>
    {coches(["<strong>Copie automatique chaque jour</strong>, vérifiée avant d'être gardée. Vous choisissez combien de copies garder.",
             "Sur PC, le dossier de votre choix : clé USB, disque externe, Google Drive ou OneDrive.",
             "Sur téléphone, un rappel chaque semaine pour envoyer une copie ailleurs (WhatsApp, Google Drive, ordinateur).",
             "Une alerte s'affiche si aucune sauvegarde n'a réussi depuis 48 heures.",
             "<strong>Protection par mot de passe</strong> au choix : chaque copie est chiffrée, illisible sans ce mot de passe, même perdue avec une clé USB.",
             "<strong>Restauration</strong> en quelques étapes, avec le code PIN de l'administrateur. Les données actuelles sont d'abord mises de côté. Elle sert aussi à changer de téléphone ou à passer du téléphone au PC."])}
    <h2 id="donnees">Vos données sont gardées chez vous</h2>
    <p>Les ventes, produits, stocks et clients sont enregistrés dans la boutique (sur l'appareil serveur : PC, tablette ou téléphone), jamais chez Eden Dev. Le compte de la boutique (e-mail, nom, pays, ville) et la licence passent par Internet.</p>
    <p>Les deux assistants IA sont facultatifs et désactivés au départ. Seul le propriétaire peut les activer :</p>
    {coches([
"<strong>Connexion à Claude et ChatGPT</strong> (<a href=\"/assistant-ia/\">assistant IA</a>, PRO et BUSINESS) : les chiffres demandés passent par la passerelle d'Eden Dev sans y être gardés, puis partent chez l'assistant choisi.",
             "<strong>Assistant boutique</strong>, dans GestiMarket" + ("" if ASSISTANT_OUVERT else " (pas encore ouvert à toutes les boutiques)") + " : la demande, ses photos et les seules fiches ou les seuls totaux utiles passent par Eden Dev sans y être gardés, puis sont traités par Claude, de la société américaine Anthropic, qui peut les garder jusqu'à 30 jours pour la sécurité. GestiMarket n'envoie ni les codes PIN, ni les noms, téléphones et dettes des clients."])}
    <p>Détails : <a href="/confidentialite/">données personnelles</a>.</p>
  </div>
</section>
{bandeau_demo()}""")

# ───────────────────────────── FAQ ─────────────────────────────
FAQ = [
    ("Qu'est-ce que GestiMarket ?",
     "GestiMarket est le logiciel de caisse et de gestion de boutique d'Eden Dev : caisse, stock, clients, dépenses, bénéfice et plan 2D/3D du magasin. Il marche sur PC Windows et sur téléphones, tablettes et TV Android."),
    ("GestiMarket marche-t-il sans Internet ?",
     "Oui. Les ventes, le stock, les clients, le plan et les rapports marchent sans Internet, et plusieurs appareils travaillent ensemble sur le Wi-Fi de la boutique ou le partage de connexion d'un téléphone. Internet sert seulement à créer le compte, payer l'abonnement, suivre la boutique de loin et recevoir les mises à jour."),
    ("Faut-il un ordinateur ?",
     "Non. Un téléphone ou une tablette Android peut garder toute la boutique, et relier d'autres caisses et une TV comme écran client (formule PRO pour relier plusieurs appareils)."),
    ("Sur quels appareils marche GestiMarket ?",
     "PC Windows 10 ou 11 (64 bits), téléphones et tablettes Android 7 ou plus récents, TV Android comme écran client. Les iPhone et iPad se relient au serveur de la boutique par Safari."),
    ("Combien coûte GestiMarket ?",
     "STARTER 5 000 FCFA par mois (1 poste), PRO 18 000 FCFA par mois (3 postes, serveur, accès par Internet, écran client), BUSINESS 50 000 FCFA par mois (10 postes). Le téléchargement est gratuit et il n'y a pas de frais de mise en place."),
    ("Y a-t-il un essai gratuit ?",
     "Oui : chaque nouvelle installation a 14 jours d'essai de la formule PRO (3 postes), même sans Internet et sans créer de compte."),
    ("Comment payer l'abonnement ?",
     "Dans GestiMarket : carte de bon achetée chez un revendeur, Orange Money (code marchand ou QR code), ou PI-SPI de la BCEAO depuis l'application de n'importe quelle banque ou portefeuille de l'UEMOA."),
    ("Que se passe-t-il à la fin de l'abonnement ?",
     "GestiMarket prévient 7, 3 et 1 jours avant. Ensuite il passe en lecture seule : les données restent consultables, les ventes sont bloquées jusqu'au paiement. Rien n'est perdu."),
    ("Où sont enregistrées mes données ?",
     "Dans la boutique, sur l'appareil serveur (PC, tablette ou téléphone), jamais chez Eden Dev. Le compte de la boutique (e-mail, nom, pays, ville) et la licence passent par Internet. Si le propriétaire active un assistant IA, ce qu'il faut pour répondre passe aussi par Internet, sans être gardé chez Eden Dev."),
    ("Comment sont faites les sauvegardes ?",
     "Une copie automatique chaque jour, vérifiée, dans le dossier de votre choix (clé USB, disque externe, Google Drive). Elle peut être protégée par un mot de passe (copie chiffrée). Une alerte s'affiche si aucune sauvegarde n'a réussi depuis 48 heures."),
    ("Comment retrouver un produit dans le magasin ?",
     "Ouvrez « Localiser un produit » (ou Ctrl + K), tapez le nom ou scannez le code-barres : le meuble clignote sur le plan, la 3D montre le chemin depuis l'entrée, et la visite guidée marche jusqu'au meuble et montre l'étage et la case."),
    ("Le plan 3D est-il obligatoire ?",
     "Non. La caisse et le stock marchent sans plan. Vous ajoutez le plan quand vous voulez, en le dessinant, à partir du plan du bâtiment, ou avec le générateur de plan."),
    ("Si je déplace ou supprime un rayon, est-ce que je perds le stock ?",
     "Non. Déplacer un meuble ne change ni le stock ni les ventes. Supprimer un meuble qui contient des produits demande le code PIN d'un responsable : les produits passent à une autre de leurs places ou deviennent « non rangés », avec leur stock et leurs ventes."),
    ("Peut-on avoir plusieurs caisses en même temps ?",
     "Oui : 3 postes avec PRO, 10 avec BUSINESS. Tous les appareils travaillent sur la même base, celle du serveur de la boutique : pas de doublons, et une vente déjà enregistrée n'est jamais comptée deux fois."),
    ("Quels moyens de paiement en caisse ?",
     "Espèces avec monnaie rendue, Orange Money, Wave, Moov, QR code PI-SPI, carte, compte client, bonus de fidélité, ou plusieurs moyens pour une même vente."),
    ("Quel matériel faut-il ?",
     "Aucun matériel spécial n'est obligatoire : un téléphone suffit. Vous pouvez ajouter une douchette (lecteur de codes-barres), une imprimante de tickets sur le PC, un tiroir-caisse branché sur l'imprimante et une TV Android comme écran client."),
    ("GestiMarket calcule-t-il le bénéfice de la boutique ?",
     "Oui, pour un mois ou pour une année. GestiMarket part des ventes, puis retire la TVA, le prix d'achat des marchandises vendues, les pertes et les dépenses (loyer, salaires, électricité, transport…). Un encadré dit ce qui manque pour que le chiffre soit juste, par exemple un produit sans prix d'achat. Seul l'administrateur voit le bénéfice et les salaires. Ces chiffres aident à gérer la boutique : ils ne remplacent pas la comptabilité demandée par les impôts."),
    ("Peut-on suivre ce que l'on doit aux fournisseurs ?",
     "Oui. À chaque réception, vous dites ce qui est payé : tout, une partie ou rien, avec la date à payer. La fiche du fournisseur montre la dette, les paiements, les avances et les marchandises rendues. Le tableau de bord prévient quand un paiement est en retard ou à faire dans les 7 jours."),
    ("Comment contrôler le personnel ?",
     "Chaque employé a son identifiant et son code PIN, avec un rôle (administrateur, gestionnaire, caissier). Les remises, annulations et retours sont confirmés par un code PIN, et le journal d'activité note qui a fait quoi et quand."),
    ("Le propriétaire peut-il suivre la boutique à distance ?",
     "Oui, avec PRO et BUSINESS : le serveur de la boutique a une adresse Internet sécurisée, et le propriétaire suit les ventes depuis l'application « Espace propriétaire ». Chaque appareil distant doit d'abord être autorisé."),
    ("GestiMarket est-il en anglais ?",
     "GestiMarket est en français et en anglais, au choix de chaque utilisateur."),
    ("Comment demander une démonstration ?",
     f"Écrivez à Eden Dev sur WhatsApp ou appelez le {TEL_LISIBLE}, ou envoyez un e-mail à {EMAIL}."),
]
ecrire("/faq/", "Questions fréquentes sur GestiMarket : prix, sans Internet, appareils, sauvegardes",
       "Toutes les réponses sur GestiMarket : fonctionnement sans Internet, appareils compatibles, prix, essai gratuit, "
       "paiement de l'abonnement, sauvegardes, plan 3D, plusieurs caisses, sécurité.",
       partage="partage-faq.jpg", fil=[ACCUEIL, ("Questions fréquentes", "/faq/")],
       ld=[{"@type": "FAQPage", "mainEntity": [
           {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in FAQ]}],
       corps=f"""
<div class="wrap page-head">
  <h1>Questions fréquentes</h1>
  <p>Vous ne trouvez pas votre réponse ? <a href="{WA_DEMO}" rel="noopener">Écrivez-nous sur WhatsApp</a>.</p>
</div>
<section class="block">
  <div class="wrap prose">
    {"".join(f'<details class="q"{" open" if i < 3 else ""}><summary>{html.escape(q)}</summary><p>{html.escape(r)}</p></details>' for i, (q, r) in enumerate(FAQ))}
  </div>
</section>
{bandeau_demo()}""")

# ───────────────────────────── pages par type de commerce ─────────────────────────────
def page_segment(chemin, titre_page, h1, intro, points, image, legende, alt, dims, formule, description, limite=None, image2=None):
    """`image2` : seconde capture sous la première (src, légende, alt, dimensions)."""
    autres = "".join(carte(i, n, "Voir ce que GestiMarket apporte.", c) for c, n, i in SEGMENTS if c != chemin)
    note = f'<p class="note-box">{limite}</p>' if limite else ""
    nom_fil = next(n for c, n, _ in SEGMENTS if c == chemin)
    captures = capture(image, alt, legende, *dims)
    if image2:
        src2, leg2, alt2, dims2 = image2
        captures = f'<div class="shots">{captures}{capture(src2, alt2, leg2, *dims2)}</div>'
    ecrire(chemin, titre_page, description, fil=[ACCUEIL, (nom_fil, chemin)], ld=[APP], priorite="0.7", corps=f"""
<div class="wrap page-head">
  <h1>{h1}</h1>
  <p>{intro}</p>
</div>
<section class="block">
  <div class="wrap split">
    <div>
      <h2>Ce que GestiMarket vous apporte</h2>
      {coches(points)}
      {note}
      <p style="margin-top:14px"><strong>Formule conseillée :</strong> {formule} · <a href="/tarifs/">voir les tarifs</a></p>
    </div>
    {captures}
  </div>
</section>
<section class="block band">
  <div class="wrap">
    <h2>Les autres commerces</h2>
    <div class="grid">{autres}</div>
  </div>
</section>
{bandeau_demo()}""")


page_segment(
    "/logiciel-caisse-boutique/",
    "Logiciel de caisse pour petite boutique, sur téléphone ou PC · GestiMarket",
    "GestiMarket pour la petite boutique de quartier",
    "Une caisse simple sur votre téléphone ou votre PC, même sans Internet : vous savez chaque soir ce que vous avez vendu et ce qu'il reste.",
    ["<strong>Caisse simple</strong> : touchez les vignettes, ou scannez à la caméra du téléphone ou à la douchette. Le total et la monnaie se calculent tout seuls.",
     "<strong>Suivi des ventes</strong> : chiffre d'affaires du jour, marge, rapports X et Z.",
     "<strong>Sorties de caisse</strong> : GestiMarket demande à quoi sert l'argent pris dans le tiroir : dépense, fournisseur, banque ou retrait du propriétaire.",
     "<strong>Dépenses et bénéfice</strong> : loyer, électricité, transport, salaires… et ce qu'il vous reste vraiment à la fin du mois.",
     "<strong>Stock</strong> : chaque vente décompte le stock, alertes de rupture et de péremption, vente au carton ou à l'unité.",
     "<strong>Clients</strong> : crédit avec un plafond, avances, prix de gros.",
     "<strong>Mobile money</strong> : Orange Money, Wave, Moov, QR code PI-SPI.",
     "<strong>Un seul téléphone suffit</strong> : pas besoin d'ordinateur ni d'Internet."],
    "caisse.jpg", "L'écran de caisse.", "Écran de caisse de GestiMarket", (1400, 788),
    "STARTER (5 000 FCFA par mois, 1 poste)",
    "Logiciel de caisse simple pour petite boutique : ventes, stock, dépenses, bénéfice, crédit client et mobile money sur un téléphone ou un PC, même sans Internet. 5 000 FCFA par mois.",
    image2=("depenses.jpg", "Les dépenses du mois, par type, avec une boutique d'exemple.",
            "Page Dépenses de GestiMarket : total payé dans le mois, part comptée dans le bénéfice et montant par type", DIM_DEPENSES))

page_segment(
    "/logiciel-superette-supermarche/",
    "Logiciel de caisse pour supérette et supermarché, multi-caisses · GestiMarket",
    "GestiMarket pour la supérette et le supermarché",
    "Plusieurs caisses, un écran client, des rayons bien rangés et un inventaire juste, même quand Internet est coupé.",
    ["<strong>Plusieurs caisses</strong> sur le Wi-Fi de la boutique : 3 postes avec PRO, 10 avec BUSINESS.",
     "<strong>Écran client</strong> sur une TV Android : articles, total et promotions.",
     "<strong>Rayons sur le plan 2D et 3D</strong> : chaque produit à sa place, meuble, étage et case.",
     "<strong>Localisation des produits</strong> : un employé retrouve un article en une seconde.",
     "<strong>Inventaire</strong> et ajustements notés avec leur auteur, réceptions des fournisseurs, prix d'achat moyen recalculé.",
     "<strong>Contrôle</strong> : sessions de caisse, rapports X et Z, rôles, codes PIN, journal d'activité.",
     "<strong>Dépenses, fournisseurs et bénéfice</strong> : ce que coûte la boutique, ce que vous devez et ce qu'il vous reste à la fin du mois. Seul l'administrateur voit les salaires et le bénéfice.",
     "<strong>Promotions</strong> et fidélité (étoiles et bonus)."],
    "plan-3d-magasin.jpg", "Une supérette de démonstration en 3D.", "Plan 3D d'une supérette dans GestiMarket", (945, 865),
    "PRO (3 postes) ou BUSINESS (10 postes)",
    "Logiciel de caisse multi-caisses pour supérette et supermarché : écran client, rayons sur le plan 3D, localisation des produits, inventaire, sans Internet.")

page_segment(
    "/logiciel-magasin-specialise/",
    "Logiciel pour magasin spécialisé : références, tailles, emplacements · GestiMarket",
    "GestiMarket pour le magasin spécialisé",
    "Quincaillerie, pièces détachées, cosmétiques, vêtements, chaussures… : beaucoup de références, et il faut les retrouver vite.",
    ["<strong>Recherche rapide</strong> par nom, code-barres, marque, référence ou catégorie.",
     "<strong>Déclinaisons</strong> : couleur, taille, pointure, capacité, contenance ou modèle, chacune avec son stock.",
     "<strong>Emplacements</strong> : rayon et réserve pour le même produit, avec une place principale.",
     "<strong>« Où est ce produit ? »</strong> : le meuble, l'étage du meuble et la case sur le plan.",
     "<strong>Fiches produits</strong> avec photo et code-barres, import depuis Excel.",
     "<strong>Dépenses, fournisseurs et bénéfice</strong> : ce que coûte la boutique, ce que vous devez et ce qu'il vous reste à la fin du mois. Seul l'administrateur voit les salaires et le bénéfice.",
     "<strong>Alertes</strong> de stock bas pour ne plus perdre de ventes."],
    "localiser-produit.jpg", "Recherche d'un produit sur le plan.", "Recherche d'un produit dans GestiMarket", (1400, 912),
    "STARTER pour un poste, PRO pour plusieurs",
    "Logiciel pour magasin spécialisé : recherche par référence, couleurs et tailles, emplacements en rayon et en réserve, plan 3D. GestiMarket par Eden Dev.")

page_segment(
    "/logiciel-gestion-depot/",
    "Gestion de stock pour dépôt et grossiste : emplacements, inventaire · GestiMarket",
    "GestiMarket pour le dépôt et le grossiste",
    "Savoir où est chaque article dans le dépôt, recevoir les fournisseurs et compter juste.",
    ["<strong>Racks et palettes sur le plan</strong>, avec leurs étages et leurs cases.",
     "<strong>Localisation des articles</strong> : rack, étage et case, en 2D ou en 3D.",
     "<strong>Réceptions des fournisseurs</strong> : le stock augmente et le prix d'achat moyen est recalculé.",
     "<strong>Comptes des fournisseurs</strong> : ce qui est payé, ce qui reste et la date à payer, les avances et les marchandises rendues. Le tableau de bord vous prévient.",
     "<strong>Dépenses et bénéfice</strong> : loyer, électricité, transport, salaires… et ce qu'il vous reste vraiment à la fin du mois.",
     "<strong>Inventaire</strong> et mouvements de stock notés avec leur auteur.",
     "<strong>Prix de gros</strong> et vente au carton ou à l'unité.",
     "<strong>Plusieurs postes</strong> : au comptoir et dans le dépôt, sur PC, tablette ou téléphone."],
    "produits-emplacements.jpg", "Les produits et leur emplacement.", "Liste des produits avec leur emplacement", (1400, 995),
    "PRO (3 postes) ou BUSINESS (10 postes)",
    "Gestion de stock pour dépôt et grossiste : emplacements sur racks et palettes, réceptions et dettes des fournisseurs, inventaire, prix de gros, sans Internet.",
    limite="Bon à savoir : GestiMarket est fait pour un dépôt qui vend (grossiste, demi-gros). Il n'a pas de module de préparation de commandes ni de suivi des livraisons.",
    image2=("compte-fournisseur.jpg", "Le compte d'un fournisseur : ce que vous lui devez, réceptions, paiements et marchandises rendues, avec une boutique d'exemple.",
            "Compte d'un fournisseur dans GestiMarket : montant dû, réceptions, paiements et marchandises rendues, avec la date à payer", DIM_FOURNISSEUR))

page_segment(
    "/logiciel-restaurant-patisserie/",
    "Logiciel de caisse pour restaurant, pâtisserie et maquis · GestiMarket",
    "GestiMarket pour le restaurant et la pâtisserie",
    "Restaurant, fast-food, pâtisserie, boulangerie, bar ou maquis : encaisser vite, préparer les commandes à l'avance sans rien oublier, et dessiner la salle.",
    ["<strong>Commandes à l'avance</strong> : gâteau d'anniversaire, plateau traiteur, repas de fête… avec la date et l'heure de retrait, la livraison, une note par article et la photo du modèle.",
     "<strong>Acompte</strong> en espèces ou en paiement mobile, réservé à la commande : au retrait, la caisse reprend le prix de la commande et le client paie le reste. Pas à pas : <a href=\"/guides/commandes-a-l-avance-acompte/\">commandes à l'avance et acompte</a>.",
     "<strong>Fiche de préparation</strong> pour le laboratoire ou la cuisine, liste à préparer, et <strong>« Prévenir »</strong> : un message WhatsApp prêt pour le client quand sa commande est prête.",
     "<strong>Plan de la salle en 2D et 3D</strong> : restaurant à table, fast-food, pâtisserie avec salon de thé, bar ou maquis avec terrasse. Tables numérotées, couverts comptés, cuisine ou laboratoire au fond.",
     "<strong>Caisse rapide</strong> : plats, boissons et gâteaux en vignettes, article libre pour ce qui n'a pas de fiche, espèces, Orange Money, Wave, Moov ou PI-SPI.",
     "<strong>Stock</strong> des boissons et des produits revendus, avec alertes de rupture et de péremption."],
    "plan-patisserie-3d.jpg", "Une pâtisserie avec salon de thé, dessinée par l'assistant du plan : laboratoire, vitrines à gâteaux, caisse et tables numérotées.",
    "Plan 3D d'une pâtisserie dans GestiMarket : four et étagères du laboratoire, vitrines à gâteaux, caisse, quatre tables de deux couverts près de l'entrée", (1400, 885),
    "STARTER pour un poste, PRO pour plusieurs",
    "Logiciel de caisse pour restaurant, pâtisserie, boulangerie et maquis : commandes à l'avance avec acompte, fiche de préparation, plan de la salle avec tables et couverts, mobile money, sans Internet.",
    limite="Bon à savoir : la prise de commande à table par les serveurs, l'écran de cuisine et le stock des ingrédients par recette ne sont pas encore dans GestiMarket.",
    image2=("commandes-patisserie.jpg", "Les commandes à l'avance : date de retrait, acompte, reste à payer, « Prévenir » et fiche de préparation.",
            "Liste des commandes à l'avance d'une pâtisserie dans GestiMarket : gâteau d'anniversaire prêt, plateau à livrer demain, gâteau de mariage, avec acompte et reste à payer", (1400, 710)))

# ───────────────────────────── pays et paiements ─────────────────────────────
UEMOA = ["Mali", "Sénégal", "Côte d'Ivoire", "Burkina Faso", "Niger", "Togo", "Bénin", "Guinée-Bissau"]
OPERATEURS = ["Orange Money", "Wave", "Moov Money", "MTN MoMo", "Airtel Money", "Free Money", "Mixx by Yas", "T-Money",
              "Flooz", "Celtiis Cash", "Telecel Money", "M-Pesa"]
lignes_pays = "".join(f"<tr><td>{p}</td><td>Franc CFA (XOF)</td><td>Oui</td></tr>" for p in UEMOA)
ecrire("/pays-et-paiements/", "GestiMarket en Afrique de l'Ouest : pays, monnaies et paiements",
       "GestiMarket au Mali, au Sénégal, en Côte d'Ivoire, au Burkina Faso, au Niger, en Guinée, au Togo, au Bénin : "
       "monnaie, Orange Money, Wave, Moov, MTN MoMo, PI-SPI de la BCEAO, langues et assistance.",
       fil=[ACCUEIL, ("Pays et paiements", "/pays-et-paiements/")], ld=[APP], priorite="0.7", corps=f"""
<div class="wrap page-head">
  <h1>Pays, monnaies et paiements</h1>
  <p>GestiMarket est fait au Mali pour les commerces d'Afrique de l'Ouest. Il s'utilise aussi ailleurs : la monnaie, les opérateurs de paiement et la langue se règlent dans la boutique.</p>
</div>
<section class="block">
  <div class="wrap prose">
    <h2>La monnaie de la boutique</h2>
    <p>Le pays choisi à la création de la boutique règle la monnaie : franc CFA dans l'UEMOA, franc guinéen en Guinée, ouguiya en Mauritanie, euro, dollar… La monnaie, son symbole et le nombre de décimales se changent ensuite dans les paramètres.</p>
    <div class="tablewrap"><table class="t">
      <tr><th>Pays</th><th>Monnaie</th><th>QR PI-SPI de la BCEAO</th></tr>
      {lignes_pays}
      <tr><td>Guinée</td><td>Franc guinéen (GNF)</td><td>Non</td></tr>
      <tr><td>Mauritanie</td><td>Ouguiya (MRU)</td><td>Non</td></tr>
      <tr><td>Autres pays</td><td>La monnaie du pays</td><td>Non</td></tr>
    </table></div>
  </div>
</section>
<section class="block band">
  <div class="wrap prose">
    <h2>Les paiements en caisse</h2>
    {coches(["<strong>Espèces</strong>, avec la monnaie à rendre calculée.",
             "<strong>Mobile money</strong> : GestiMarket connaît déjà " + ", ".join(OPERATEURS) + ". Vous ajoutez ceux que votre boutique accepte, avec votre numéro marchand et votre QR, qui s'affiche sur l'écran client.",
             "<strong>PI-SPI (BCEAO)</strong> : un QR avec le montant exact, payé depuis l'application de n'importe quelle banque ou portefeuille de l'UEMOA, en francs CFA.",
             "<strong>Carte</strong>, <strong>compte client</strong> (fonds déposés ou crédit plafonné), <strong>bonus de fidélité</strong>, ou plusieurs moyens pour une même vente."])}
    <p>GestiMarket ne touche pas à l'argent : le client paie directement sur le compte de la boutique. Pas à pas : <a href="/guides/orange-money-wave-caisse/">encaisser Orange Money, Wave, Moov et PI-SPI</a>.</p>
  </div>
</section>
<section class="block">
  <div class="wrap prose">
    <h2>Langues</h2>
    <p>GestiMarket est en <strong>français</strong> et en <strong>anglais</strong>, au choix de chaque utilisateur.</p>
    <h2>L'abonnement</h2>
    <p>Les prix sont en francs CFA : STARTER 5 000, PRO 18 000, BUSINESS 50 000 FCFA par mois (<a href="/tarifs/">tarifs</a>). L'abonnement se paie dans GestiMarket par carte de bon, Orange Money ou PI-SPI. Depuis un autre pays, écrivez à Eden Dev sur WhatsApp pour trouver le moyen le plus simple.</p>
    <h2>L'assistance</h2>
    <p>Eden Dev aide les boutiques à distance, par WhatsApp, téléphone et e-mail, en français et en anglais : {TEL_LISIBLE}, {EMAIL}.</p>
  </div>
</section>
{bandeau_demo()}""")

# ───────────────────────────── à propos ─────────────────────────────
ETAPES = [
    ("Novembre 2026", ["Compte client : dettes, fonds déposés, client fidèle avec étoiles et bonus (0.19)",
                       "Un téléphone ou une tablette comme serveur de la boutique, la TV comme écran client, l'espace propriétaire (0.21)",
                       "Mise à jour en un clic sur Windows, signée par Eden Dev (0.28)",
                       "Couleurs et tailles, chacune avec son stock (0.32)",
                       "QR de paiement PI-SPI de la BCEAO (0.35)"]),
    ("Décembre 2026", ["Article libre : vendre un article qui n'a pas encore de fiche (0.36)",
                       "Le site gestimarket.shop et l'application Android signée par Eden Dev (0.37)",
                       "Versions du plan du magasin (0.38)",
                       "Plan pour restaurants, pâtisseries et bars, et commandes à l'avance avec acompte (0.39 et 0.40)",
                       "Assistant IA : posez vos questions sur la boutique à Claude ou ChatGPT, en lecture seule (0.41)",
                       "Produits en 3D dans les rayons, d'après leur photo (0.43), puis gâteaux, plats et tables dressées en 3D (0.45)",
                       "Dépenses, dettes aux fournisseurs et bénéfice net de la boutique (0.48)"]),
]
ecrire("/a-propos/", "À propos d'Eden Dev, l'éditeur malien de GestiMarket",
       "Eden Dev est l'éditeur malien de GestiMarket, logiciel de caisse, de stock et de plan 3D du magasin pour les commerces "
       "d'Afrique de l'Ouest. Nos engagements, les étapes récentes et nos contacts.",
       fil=[ACCUEIL, ("À propos d'Eden Dev", "/a-propos/")], priorite="0.6",
       ld=[APP, {"@type": "AboutPage", "url": f"{SITE}/a-propos/", "name": "À propos d'Eden Dev",
                 "inLanguage": "fr", "mainEntity": {"@id": ORG["@id"]}}], corps=f"""
<div class="wrap page-head">
  <h1>Eden Dev, l'éditeur de GestiMarket</h1>
  <p>Eden Dev est un éditeur de logiciels du Mali. Nous créons GestiMarket, le logiciel de caisse, de stock et de plan 3D du magasin pour les boutiques, supérettes, supermarchés, grossistes et restaurants d'Afrique de l'Ouest.</p>
</div>
<section class="block">
  <div class="wrap prose">
    <h2>Pourquoi GestiMarket</h2>
    <p>Beaucoup de commerces tiennent encore leurs ventes, leur stock et leurs crédits dans des cahiers, avec des coupures d'Internet fréquentes et des clients qui paient de plus en plus par téléphone. GestiMarket est pensé pour ces conditions : il marche sans Internet, sur un simple téléphone Android comme sur un PC, et il connaît le mobile money de la région.</p>
    <h2>Nos engagements</h2>
    {coches(["<strong>Vos données sont gardées dans la boutique</strong>, sur votre PC, votre tablette ou votre téléphone, jamais chez Eden Dev. Un assistant IA, si vous l'activez, reçoit seulement ce qu'il faut pour répondre.",
             "<strong>La boutique ne s'arrête pas</strong> quand Internet coupe.",
             "<strong>Des logiciels signés</strong> par Eden Dev, et des mises à jour vérifiées avant d'être installées.",
             "<strong>Des prix publics</strong>, en francs CFA, sans frais de mise en place.",
             "<strong>Pas de faux avis</strong> : les témoignages viendront de vraies boutiques, avec leur accord écrit.",
             "<strong>Une aide en français</strong>, par WhatsApp, téléphone et e-mail."])}
  </div>
</section>
<section class="block band">
  <div class="wrap prose">
    <h2>Quelques étapes récentes</h2>
    {"".join(f"<h3>{mois}</h3>" + coches(items) for mois, items in ETAPES)}
    <p>Toutes les versions et leurs notes : <a href="https://github.com/lasscientifique/gestimarket/releases" rel="noopener">GitHub</a>.</p>
  </div>
</section>
<section class="block">
  <div class="wrap prose">
    <h2>Nous contacter</h2>
    {coches([f"WhatsApp et téléphone : <a href=\"https://wa.me/{WA_NUM}\" rel=\"noopener\">{TEL_LISIBLE}</a>",
             f"E-mail : <a href=\"mailto:{EMAIL}\">{EMAIL}</a>",
             f"Nos vidéos : <a href=\"{YOUTUBE}\" rel=\"noopener\">chaîne YouTube GestiMarket</a>",
             "Pays : Mali. Nous aidons les boutiques à distance dans toute l'Afrique de l'Ouest.",
             f"<a href=\"{MANUEL}\" rel=\"noopener\">Manuel d'utilisation (PDF)</a>"])}
  </div>
</section>
{bandeau_demo()}""")

# ───────────────────────────── guides ─────────────────────────────
GUIDES_URL = {g["slug"]: f"/guides/{g['slug']}/" for g in GUIDES}
FIL_GUIDES = ("Guides pratiques", "/guides/")
ecrire("/guides/", "Guides pratiques pour les commerçants : stock, crédit, inventaire, mobile money · GestiMarket",
       "Guides gratuits pour boutiques, supérettes et restaurants d'Afrique de l'Ouest : gérer le stock, vendre à crédit, "
       "faire l'inventaire, encaisser Orange Money et Wave, caisse sans Internet, rayons, commandes à l'avance.",
       fil=[ACCUEIL, FIL_GUIDES], priorite="0.7",
       ld=[{"@type": "CollectionPage", "url": f"{SITE}/guides/", "name": "Guides pratiques GestiMarket", "inLanguage": "fr",
            "publisher": {"@id": ORG["@id"]},
            "mainEntity": {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": SITE + GUIDES_URL[g["slug"]], "name": g["h1"]}
                for i, g in enumerate(GUIDES)]}}], corps=f"""
<div class="wrap page-head">
  <h1>Guides pratiques</h1>
  <p>Des conseils concrets pour tenir une boutique, une supérette ou un restaurant. Ils valent avec ou sans logiciel ; chaque guide montre ensuite comment le faire dans GestiMarket.</p>
</div>
<section class="block">
  <div class="wrap">
    <div class="grid">
      {"".join(carte(g["icone"], g["h1"], g["court"], GUIDES_URL[g["slug"]]) for g in GUIDES)}
    </div>
  </div>
</section>
{bandeau_demo()}""")

for g in GUIDES:
    url = GUIDES_URL[g["slug"]]
    article = {
        "@type": "Article", "headline": g["h1"], "description": g["description"], "inLanguage": "fr",
        "image": f"{SITE}/assets/img/{g['image']}", "datePublished": GUIDES_PUBLIE, "dateModified": GUIDES_PUBLIE,
        "author": {"@id": ORG["@id"]}, "publisher": {"@id": ORG["@id"]}, "mainEntityOfPage": SITE + url,
        "about": {"@id": APP["@id"]},
    }
    faq_ld = {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": r}} for q, r in g["faq"]]}
    lies = "".join(carte(GUIDES[[x["slug"] for x in GUIDES].index(s)]["icone"],
                         GUIDES[[x["slug"] for x in GUIDES].index(s)]["h1"],
                         GUIDES[[x["slug"] for x in GUIDES].index(s)]["court"], GUIDES_URL[s]) for s in g["lies"])
    ecrire(url, g["titre"], g["description"], partage=g["partage"], type_og="article", priorite="0.6",
           fil=[ACCUEIL, FIL_GUIDES, (g["h1"], url)], ld=[article, faq_ld], corps=f"""
<div class="wrap page-head">
  <h1>{g["h1"]}</h1>
  <p>{g["chapo"]}</p>
  <p class="muted" style="font-size:14px;margin-top:8px">Guide Eden Dev · <time datetime="{GUIDES_PUBLIE}">16 décembre 2026</time></p>
</div>
<section class="block">
  <div class="wrap prose">
    <div class="note-box"><strong>En bref</strong>{coches(g["bref"])}</div>
    {g["corps"]}
    <h2>Questions fréquentes</h2>
    {"".join(f'<details class="q"><summary>{html.escape(q)}</summary><p>{html.escape(r)}</p></details>' for q, r in g["faq"])}
  </div>
</section>
<section class="block band">
  <div class="wrap">
    <h2>À lire aussi</h2>
    <div class="grid">{lies}</div>
    <p style="margin-top:14px"><a href="/guides/">Tous les guides</a></p>
  </div>
</section>
{bandeau_demo()}""")

# ───────────────────────────── vidéos ─────────────────────────────
# Seulement les versions avec une vraie voix (Tony, ElevenLabs), compressées pour le site (1280×720), dans video/.
# Une vidéo dont le fichier n'est pas encore dans video/ n'est pas affichée : elle apparaît dès qu'on l'y met
# (remplir alors « duree » et « date »). Version anglaise : le même nom avec « _en » (GestiMarket_demo_3D_en.mp4) ;
# sans elle, la page anglaise montre la version française et le dit.
VIDEOS = [
    {"id": "presentation", "fichier": "GestiMarket_presentation.mp4", "affiche": "presentation.jpg",
     "duree": 106, "date": "2026-12-24T00:30:00Z", "youtube": "3HJ6JcpTLW8", "short": "snb9Nim1LLs",
     "fr": ("Présentation de GestiMarket",
            "La caisse et l'écran client, le paiement en espèces, Orange Money, Moov ou PI-SPI, le ticket, le plan 2D et 3D, "
            "les rôles et les codes PIN, la sauvegarde quotidienne, et les ventes suivies sur le téléphone.",
            "/fonctionnement/", "Comment fonctionne GestiMarket"),
     "en": ("GestiMarket overview",
            "The till and the customer display, payment in cash, Orange Money, Moov or PI-SPI, the receipt, the 2D and 3D plan, "
            "roles and PIN codes, the daily backup, and sales followed on the phone.")},
    {"id": "plan-3d", "fichier": "GestiMarket_demo_3D.mp4", "affiche": "demo-3d.jpg",
     "duree": SECONDES_3D, "date": "2026-12-24T00:30:00Z", "youtube": "O59Kzbm6EQM", "short": "o7RAzfc6J2c",
     "fr": ("Démo du plan 2D et 3D",
            "Une supérette de démonstration : les produits en 3D dans les rayons, avec leur prix, le plan proposé à partir "
            "des dimensions, le plan du bâtiment importé, un produit rangé dans sa case, sa photo transformée en article "
            "en 3D, le sucre retrouvé avec le chemin depuis l'entrée, puis la vente, le stock qui baisse et la vente sur "
            "le téléphone du gérant.",
            "/plan-3d/", "Le plan 2D et 3D"),
     "en": ("2D and 3D plan demo",
            "A demonstration mini-market: the products in 3D on the shelves, with their prices, the plan suggested from the "
            "room size, the building plan imported, a product put in its slot, its photo turned into a 3D item, the sugar "
            "found with the path from the entrance, then the sale, the stock going down and the sale on the manager's phone.")},
    {"id": "sugu-eden", "fichier": "GestiMarket_demo_Sugu_Eden.mp4", "affiche": "demo-sugu-eden.jpg",
     "duree": 42, "date": "2026-12-25T04:00:00Z", "youtube": "q4hlVfRVeyk", "short": "BJv5_5WWQaQ",
     "fr": ("Démo Sugu Eden : vendre aussi sur Internet",
            "Une supérette de démonstration entre son numéro WhatsApp, coche ses produits et les met en ligne sur Sugu Eden. "
            "L'acheteur voit la photo, le prix et la disponibilité, puis commande sur WhatsApp avec un message déjà écrit.",
            "/tarifs/", "Sugu Eden est inclus dans PRO et BUSINESS"),
     "en": ("Sugu Eden demo: sell online too",
            "A demonstration mini-market enters its WhatsApp number, ticks its products and puts them online on Sugu Eden. "
            "The buyer sees the photo, the price and the availability, then orders on WhatsApp with a message already written.")},
    {"id": "restaurant", "fichier": "GestiMarket_demo_restaurant.mp4", "affiche": "demo-restaurant.jpg",
     "duree": 96, "date": "2026-12-25T00:45:00Z", "youtube": "qzZpedeT2pE", "short": "YSlhWVuURLY",
     "fr": ("Démo restaurant et pâtisserie",
            "Le restaurant fictif Le Fleuve : la salle en 3D avec ses tables dressées, ses fauteuils et ses coins salon, la "
            "vitrine à gâteaux et l'étagère à pains, les couverts, la caisse avec le plat du jour et Orange Money, un gâteau "
            "commandé avec acompte, le message WhatsApp au client, le retrait, le stock, et le téléphone de la direction.",
            "/logiciel-restaurant-patisserie/", "GestiMarket pour les restaurants et pâtisseries"),
     "en": ("Restaurant and pastry shop demo",
            "Le Fleuve, a fictional restaurant: the dining room in 3D with its set tables, armchairs and sofa corners, the "
            "cake counter and the bread shelf, the seats, the till with the dish of the day and Orange Money, a cake ordered "
            "with a deposit, the WhatsApp message to the customer, the pickup, the stock, and the manager's phone.")},
    {"id": "demo-complete", "fichier": "GestiMarket_demo_complete.mp4", "affiche": "demo-complete.jpg",
     "duree": None, "date": None,
     "fr": ("Démo complète d'un restaurant-pâtisserie",
            "Une journée au restaurant fictif Le Fleuve : le plan des deux niveaux, la carte importée depuis Excel, l'équipe "
            "et ses codes PIN, une promotion, la caisse et l'écran du client, les commandes à l'avance, la fidélité, une "
            "livraison, les alertes de stock, la clôture de caisse, le rapport du jour et le téléphone de la direction.",
            "/logiciel-restaurant-patisserie/", "GestiMarket pour les restaurants et pâtisseries"),
     "en": ("Full demo of a restaurant and pastry shop",
            "A day at Le Fleuve, a fictional restaurant: the plan of both floors, the menu imported from Excel, the team "
            "and their PIN codes, a promotion, the till and the customer display, advance orders, loyalty, a delivery, "
            "stock alerts, closing the till, the daily report and the manager's phone.")},
]


def video_dispo(v, langue="fr"):
    """Fichier de la vidéo dans cette langue (ou la version française), None s'il n'est pas encore sur le site."""
    if langue == "en":
        en = v["fichier"].replace(".mp4", "_en.mp4")
        if os.path.isfile(os.path.join(RACINE, "video", en)):
            return en
    return v["fichier"] if os.path.isfile(os.path.join(RACINE, "video", v["fichier"])) else None


def duree_texte(s, langue="fr"):
    m, s = divmod(int(round(s)), 60)
    if langue == "en":
        return f"{m} min {s:02d} s" if m else f"{s} seconds"
    return f"{m} min {s:02d}" if m else f"{s} secondes"


def video_ld(v, langue="fr"):
    fichier = video_dispo(v, langue)
    titre, texte = v[langue][0], v[langue][1]
    ld = {"@type": "VideoObject", "@id": f"{SITE}{'/en' if langue == 'en' else ''}/videos/#{v['id']}",
          "name": titre, "description": texte, "thumbnailUrl": f"{SITE}/video/{v['affiche']}",
          "contentUrl": f"{SITE}/video/{fichier}", "uploadDate": v["date"],
          "inLanguage": "en" if fichier.endswith("_en.mp4") else "fr", "publisher": {"@id": ORG["@id"]}}
    if v["duree"]:
        m, s = divmod(int(round(v["duree"])), 60)
        ld["duration"] = f"PT{m}M{s}S"
    return ld


def section_video(v, i, langue="fr"):
    fichier = video_dispo(v, langue)
    titre, texte = v[langue][0], v[langue][1]
    infos = []
    if v["duree"]:
        infos.append(duree_texte(v["duree"], langue))
    if langue == "en" and not fichier.endswith("_en.mp4"):
        infos.append("French voice-over; English version on the way")
    lien = ""
    if langue == "fr" and len(v["fr"]) > 2:
        lien = f'<p><a href="{v["fr"][2]}">{v["fr"][3]}</a></p>'
    if v.get("youtube"):  # la même vidéo sur la chaîne YouTube (sous-titres en 4 langues) et sa version courte
        yt = (f'<a href="https://www.youtube.com/watch?v={v["youtube"]}" rel="noopener">'
              f'{"Watch on YouTube" if langue == "en" else "Regarder sur YouTube"}</a> '
              + ("(subtitles in French, English, Arabic and Portuguese)" if langue == "en" else
                 "(sous-titres en français, anglais, arabe et portugais)"))
        if v.get("short"):
            yt += (f' · <a href="https://www.youtube.com/shorts/{v["short"]}" rel="noopener">'
                   f'{"Short version for the phone" if langue == "en" else "Version courte pour le téléphone"}</a>')
        lien = f"<p>{yt}</p>" + lien
    return f"""
<section class="block{' band' if i % 2 == 0 else ''}" id="{v['id']}">
  <div class="wrap split">
    <div>
      <h2>{titre}</h2>
      <p class="sub">{texte}</p>
      {f'<p class="muted">{" · ".join(infos)}</p>' if infos else ""}
      {lien}
    </div>
    <div class="video">
      <video src="/video/{fichier}" poster="/video/{v['affiche']}" controls preload="none" playsinline></video>
    </div>
  </div>
</section>"""


VIDEOS_FR = [v for v in VIDEOS if video_dispo(v)]

# Vidéos d'aide pas à pas : celles du bouton Aide du logiciel (pré-release « aide », refilmées à chaque version, voix de
# Tony). Titres identiques à ceux du logiciel (src/lib/videos.ts et src/i18n/en.ts).
AIDE = "https://github.com/lasscientifique/gestimarket/releases/download/aide"
AIDE_VIDEOS = [
    ("vente", "Faire une vente", "Make a sale"),
    ("paiement-mobile", "Encaisser par Orange Money", "Take an Orange Money payment"),
    ("compte-client", "Compte client : versement et achat avec les fonds", "Customer account: deposit and purchase with the funds"),
    ("caisse", "Ouvrir et fermer la caisse", "Open and close the till"),
    ("produit", "Ajouter un produit", "Add a product"),
    ("localiser", "Localiser un produit et faire la visite", "Locate a product and take the visit"),
]
# Les mêmes vidéos d'aide sur la chaîne YouTube (publiques depuis le 22 décembre 2026) : identifiant de la vidéo
# française et de la vidéo anglaise, et les deux playlists « Aide GestiMarket » et « GestiMarket help ».
AIDE_YOUTUBE = {
    "vente": ("GoZT3o6_LhQ", "znSiZZBaBgw"),
    "paiement-mobile": ("SiUb69vPegI", "qA8RoTEw21U"),
    "compte-client": ("Kn7nGl_0Tm8", "7CaUZdByMac"),
    "caisse": ("g-u7KydTbDQ", "ouJLv7zrCiY"),
    "produit": ("hsXqQ3gsJiM", "Wb9wj0v8jlU"),
    "localiser": ("PgAJUNLRatk", "qQUN-UO2O5o"),
}
AIDE_PLAYLIST = {"fr": "PLBlWN4j7zXY0", "en": "PLClBkqS-phvE"}


def section_aide(langue="fr"):
    fr = langue == "fr"

    def lien_youtube(i):
        yt = AIDE_YOUTUBE[i][0 if fr else 1]
        return (f'<p class="aide-yt"><a href="https://www.youtube.com/watch?v={yt}" rel="noopener">'
                f'{"Regarder sur YouTube" if fr else "Watch on YouTube"}</a></p>')

    cartes = "".join(
        f'<figure class="aide-video"><video src="{AIDE}/{i}-{langue}.mp4" controls preload="metadata" playsinline></video>'
        f'<figcaption>{t_fr if fr else t_en}</figcaption>{lien_youtube(i)}</figure>' for i, t_fr, t_en in AIDE_VIDEOS)
    titre = "Vidéos d'aide pas à pas" if fr else "Step-by-step help videos"
    texte = ("Les mêmes vidéos que dans le bouton Aide du logiciel, filmées dans GestiMarket en français. "
             "Chacune montre une tâche du quotidien, du début à la fin." if fr else
             "The same videos as in the software's Help button, filmed in GestiMarket in English. "
             "Each one shows an everyday task, from start to finish.")
    playlist = f'https://www.youtube.com/playlist?list={AIDE_PLAYLIST[langue]}'
    texte_yt = (f'Elles sont aussi sur YouTube, dans la playlist <a href="{playlist}" rel="noopener">Aide GestiMarket</a>.'
                if fr else
                f'They are also on YouTube, in the <a href="{playlist}" rel="noopener">GestiMarket help</a> playlist.')
    return f"""
<section class="block" id="aide">
  <div class="wrap">
    <h2>{titre}</h2>
    <p class="sub">{texte}</p>
    <p>{texte_yt}</p>
    <div class="grid">{cartes}</div>
  </div>
</section>"""

VIDEOS_EN = [v for v in VIDEOS if video_dispo(v, "en")]

ecrire("/videos/", "Vidéos de GestiMarket : présentation et démos du logiciel de caisse · Eden Dev",
       "Les vidéos de GestiMarket, filmées dans le vrai logiciel avec des boutiques de démonstration : présentation, "
       "plan 2D et 3D, vente en ligne avec Sugu Eden, restaurant et pâtisserie. Caisse, stock et plan du magasin, par Eden Dev.",
       fil=[ACCUEIL, ("Vidéos", "/videos/")], ld=[APP, *[video_ld(v) for v in VIDEOS_FR]], priorite="0.7",
       versions={"fr": "/videos/", "en": "/en/videos/"}, corps=f"""
<div class="wrap page-head">
  <h1>Les vidéos de GestiMarket</h1>
  <p>Filmées dans le vrai logiciel, avec des boutiques de démonstration. Partagez-les sur WhatsApp avec l'adresse de cette page : <strong>gestimarket.shop/videos</strong></p>
  <p><a class="btn btn-outline" href="{YOUTUBE}" rel="noopener">{ico("play")}Notre chaîne YouTube</a></p>
</div>
{"".join(section_video(v, i) for i, v in enumerate(VIDEOS_FR))}
{section_aide()}
{bandeau_demo()}""")

ecrire("/en/videos/", "GestiMarket videos: overview and demos of the point-of-sale software · Eden Dev",
       "GestiMarket videos, filmed in the real software with demonstration shops: overview, 2D and 3D plan, "
       "selling online with Sugu Eden, restaurant and pastry shop. Till, stock and shop plan, by Eden Dev.",
       fil=[("Home", "/"), ("Videos", "/en/videos/")], ld=[APP, *[video_ld(v, "en") for v in VIDEOS_EN]],
       priorite="0.5", lang="en", versions={"fr": "/videos/", "en": "/en/videos/"}, corps=f"""
<div class="wrap page-head">
  <h1>GestiMarket videos</h1>
  <p>Filmed in the real software, with demonstration shops. GestiMarket works in French and English.</p>
  <p><a class="btn btn-outline" href="{YOUTUBE}" rel="noopener">{ico("play")}Our YouTube channel</a></p>
</div>
{"".join(section_video(v, i, "en") for i, v in enumerate(VIDEOS_EN))}
{section_aide("en")}
<section class="block"><div class="wrap"><div class="cta-band">
    <div><h2>See GestiMarket in your shop</h2><p>Eden Dev shows you GestiMarket with your own products. Message us on WhatsApp.</p></div>
    <div class="btns">
      <a class="btn btn-primary" href="https://wa.me/{WA_NUM}" rel="noopener">{ico("chat")}WhatsApp {TEL_LISIBLE}</a>
      <a class="btn btn-outline" href="/telecharger/">{ico("download")}Download</a>
    </div></div></div></section>""")

# ───────────────────────────── assistant IA (0.41), données personnelles, conditions ─────────────────────────────
def md_html(texte, decalage=0):
    """Markdown simple des textes livrés avec l'application (titres, listes, tableaux, gras) → HTML."""
    def enligne(t):
        return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html.escape(t, quote=False))
    out, liste, table = [], [], []

    def vider():
        if liste:
            out.append("<ul>" + "".join(f"<li>{enligne(x)}</li>" for x in liste) + "</ul>")
            liste.clear()
        if table:
            tete, *lignes = table
            out.append('<div class="tablewrap"><table class="t"><tr>' + "".join(f"<th>{enligne(c)}</th>" for c in tete)
                       + "</tr>" + "".join("<tr>" + "".join(f"<td>{enligne(c)}</td>" for c in r) + "</tr>" for r in lignes)
                       + "</table></div>")
            table.clear()
    for brut in texte.splitlines():
        ligne = brut.strip()
        if ligne.startswith("|"):
            cellules = [c.strip() for c in ligne.strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cellules):
                if liste:
                    vider()
                table.append(cellules)
            continue
        if ligne.startswith("- "):
            if table:
                vider()
            liste.append(ligne[2:])
            continue
        vider()
        if not ligne:
            continue
        m = re.match(r"(#+) (.*)", ligne)
        if m:
            n = min(len(m.group(1)) + decalage, 4)
            out.append(f"<h{n}>{enligne(m.group(2))}</h{n}>")
        else:
            out.append(f"<p>{enligne(ligne)}</p>")
    vider()
    return "\n".join(out)


def texte_app(langue, nom):
    """(titre, corps) d'un texte de docs/conditions : la première ligne « # Titre » est le titre."""
    with open(os.path.join(APP_DOCS, langue, nom), encoding="utf-8") as f:
        t = f.read().strip()
    premiere, _, reste = t.partition("\n")
    return premiere.lstrip("# ").strip(), reste


OUTILS_IA = [  # outils du connecteur (passerelle gm-mcp), tous en lecture seule
    ("list_shops", "Vos boutiques, et si leur appareil serveur est en ligne.", "Your shops, and whether their server device is online."),
    ("get_sales_summary", "Chiffre d'affaires, nombre de ventes, marge, remises, part à crédit, moyens de paiement, jour par jour.",
     "Revenue, number of sales, margin, discounts, credit part, payment methods, day by day."),
    ("get_top_products", "Produits les plus vendus : quantité, montant, marge.", "Best-selling products: quantity, revenue, margin."),
    ("get_stock_alerts", "Ruptures, stock bas, péremptions proches, valeur du stock.", "Out of stock, low stock, expiry dates soon, stock value."),
    ("search_products", "Prix, stock, fournisseur et place dans le magasin (meuble, étage, case).",
     "Price, stock, supplier and place in the shop (fixture, level, slot)."),
    ("list_customer_debts", "Qui doit combien, et fonds déposés par les clients (nom et montants seulement).",
     "Who owes how much, and funds deposited by customers (name and amounts only)."),
    ("get_customer_statement", "Relevé d'un client : achats à crédit, paiements, solde.", "A customer's statement: credit purchases, payments, balance."),
    ("list_pickup_orders", "Commandes à retirer : aujourd'hui, demain, en retard, prêtes ; acomptes.",
     "Orders to collect: today, tomorrow, late, ready; deposits."),
    ("get_cash_status", "Caisses ouvertes et clôturées, écarts de caisse.", "Open and closed tills, till differences."),
]
VERSIONS_IA = {"fr": "/assistant-ia/", "en": "/en/ai-assistant/"}
VERSIONS_DONNEES = {"fr": "/confidentialite/", "en": "/en/privacy/"}
VERSIONS_CONDITIONS = {"fr": "/conditions/", "en": "/en/terms/"}
FIL_IA = [ACCUEIL, ("Assistant IA", "/assistant-ia/")]

ecrire("/assistant-ia/", "Assistant IA : vos chiffres de boutique dans Claude ou ChatGPT | GestiMarket",
       "Posez vos questions sur votre boutique à Claude ou ChatGPT : ventes du jour, ruptures, dettes des clients, commandes, "
       "caisses. Connecteur GestiMarket en lecture seule, formules PRO et BUSINESS.",
       fil=FIL_IA, priorite="0.7", versions=VERSIONS_IA,
       ld=[APP, {"@type": "WebPage", "url": f"{SITE}/assistant-ia/", "name": "Assistant IA de GestiMarket", "inLanguage": "fr"}],
       corps=f"""
<div class="wrap page-head">
  <h1>Assistant IA : demandez vos chiffres à Claude ou ChatGPT</h1>
  <p>Depuis GestiMarket 0.41, votre assistant IA peut lire votre boutique au moment où vous lui posez une question. Il ne peut rien vendre, rien modifier, rien effacer. Inclus dans les formules PRO et BUSINESS.</p>
</div>
<section class="block">
  <div class="wrap prose">
    <h2>Ce que vous pouvez demander</h2>
    {coches(["« Combien j'ai vendu aujourd'hui, et combien en Orange Money ? »",
             "« Quels produits sont en rupture ou bientôt périmés ? »",
             "« Où est rangé le lait en poudre, et combien il en reste ? »",
             "« Qui me doit de l'argent ? Montre-moi le relevé d'Awa. »",
             "« Quelles commandes sont à retirer demain ? »",
             "« La caisse d'hier soir avait-elle un écart ? »",
             "« Quels sont mes 10 produits les plus vendus ce mois-ci ? »"])}
    <p>L'assistant répond avec les chiffres de la boutique, dans votre langue. Il peut aussi les comparer, les expliquer ou en faire un tableau.</p>
    <h2>Ce qu'il ne peut pas faire</h2>
    {coches(["Vendre, modifier ou effacer quoi que ce soit : il lit seulement.",
             "Voir le téléphone ou l'adresse de vos clients : seulement leur nom et les montants.",
             "Voir une catégorie que vous n'avez pas cochée (ventes, stock et produits, clients, commandes, caisses).",
             "Lire la boutique quand son appareil serveur est éteint ou sans Internet."])}
    <h2>Mettre en marche, en 3 étapes</h2>
    <h3>1. Dans GestiMarket</h3>
    <p>Sur l'appareil serveur de la boutique, avec le compte administrateur : <strong>Paramètres → Réseau & mobile → Connexion à Claude et ChatGPT</strong> (« Assistant IA » avant la version 0.44). Cochez « Autoriser un assistant IA à lire la boutique », choisissez ce qu'il peut voir, puis enregistrez. L'accès depuis Internet doit être en marche.</p>
    <h3>2. Dans votre assistant</h3>
    <p><strong>Claude</strong> (claude.ai ou application) : GestiMarket est dans le <strong>répertoire des connecteurs de Claude</strong>. Ouvrez <a href="https://claude.ai/directory/gestimarket" rel="noopener">claude.ai/directory/gestimarket</a> (ou Répertoire, puis cherchez « GestiMarket »), puis cliquez « Connecter ».</p>
    <p>Sinon, ajoutez-le comme connecteur personnalisé (Paramètres → Connecteurs → Ajouter → connecteur personnalisé). Nom : GestiMarket. Adresse :</p>
    <p><code>{MCP_URL}</code></p>
    <p><strong>ChatGPT</strong> : l'ajout d'un connecteur par son adresse dépend de votre abonnement ChatGPT (mode développeur). Utilisez la même adresse.</p>
    <h3>3. Connectez-vous</h3>
    <p>L'assistant ouvre la page d'accord de GestiMarket. Connectez-vous avec le compte GestiMarket de la boutique (e-mail ou numéro WhatsApp), puis cliquez « Autoriser ». C'est fait : posez votre question.</p>
    <h2>Sécurité et confidentialité</h2>
    {coches(["<strong>Seul le compte propriétaire</strong> de la boutique peut connecter un assistant. L'appareil serveur vérifie le compte à chaque question.",
             "<strong>Rien n'est gardé chez Eden Dev</strong> : la passerelle fait passer la question et la réponse sans les enregistrer. Elle garde seulement l'heure des questions, une heure, pour limiter leur nombre (120 par heure).",
             "Les chiffres demandés partent chez l'éditeur de l'assistant choisi (Anthropic pour Claude, OpenAI pour ChatGPT), selon ses propres règles.",
             "<strong>Chaque question est notée</strong> dans le journal d'activité de la boutique, et GestiMarket affiche le nombre de questions des 30 derniers jours.",
             "<strong>Couper l'accès</strong> : décochez la case dans GestiMarket et enregistrez, c'est immédiat. Retirez aussi le connecteur dans l'assistant."])}
    <p>Les réponses sont rédigées par l'assistant et peuvent contenir des erreurs : avant une décision importante, vérifiez dans GestiMarket. Détails : <a href="/confidentialite/">données personnelles</a> et <a href="/conditions/">conditions d'utilisation</a>.</p>
    <h2>Les outils du connecteur</h2>
    <p>Tous en lecture seule. L'assistant choisit lui-même l'outil qui répond à votre question.</p>
    <div class="tablewrap"><table class="t"><tr><th>Outil</th><th>Ce qu'il lit</th></tr>
      {"".join(f"<tr><td><code>{n}</code></td><td>{fr}</td></tr>" for n, fr, _ in OUTILS_IA)}
    </table></div>
    <h2>Prix</h2>
    <p>Inclus sans supplément dans les formules <a href="/tarifs/">PRO et BUSINESS</a>. L'assistant lui-même (Claude, ChatGPT) a ses propres formules, gratuites ou payantes, chez son éditeur.</p>
    <p lang="en"><a href="/en/ai-assistant/">Read this page in English</a></p>
  </div>
</section>
{bandeau_demo()}""")

ecrire("/en/ai-assistant/", "AI assistant: your shop's figures in Claude or ChatGPT | GestiMarket",
       "Ask Claude or ChatGPT about your shop: today's sales, out-of-stock products, customer debts, orders, tills. "
       "Read-only GestiMarket connector, PRO and BUSINESS plans.",
       lang="en", versions=VERSIONS_IA, priorite="0.5",
       fil=[("Home", "/"), ("AI assistant", "/en/ai-assistant/")],
       ld=[APP, {"@type": "WebPage", "url": f"{SITE}/en/ai-assistant/", "name": "GestiMarket AI assistant", "inLanguage": "en"}],
       corps=f"""
<div class="wrap page-head">
  <h1>AI assistant: ask Claude or ChatGPT for your shop's figures</h1>
  <p>Since GestiMarket 0.41, your AI assistant can read your shop at the moment you ask a question. It cannot sell, change or delete anything. Included in the PRO and BUSINESS plans.</p>
</div>
<section class="block">
  <div class="wrap prose">
    <p>GestiMarket is point-of-sale, stock and shop-layout software by Eden Dev (Mali), used by shops, mini-markets, supermarkets and wholesalers in West Africa. It works on Windows PCs and Android phones and tablets, even without Internet: one device is the shop's server and keeps the data.</p>
    <h2>What you can ask</h2>
    {coches(["“How much did I sell today, and how much by Orange Money?”",
             "“Which products are out of stock or expiring soon?”",
             "“Where is the powdered milk, and how much is left?”",
             "“Who owes me money? Show me Awa's statement.”",
             "“Which orders are to be collected tomorrow?”",
             "“Was there a difference in last night's till?”",
             "“What are my 10 best-selling products this month?”"])}
    <h2>What it cannot do</h2>
    {coches(["Sell, change or delete anything: it only reads.",
             "See your customers' phone numbers or addresses: only their name and amounts.",
             "See a category you have not ticked (sales, stock and products, customers, orders, tills).",
             "Read the shop when its server device is off or offline."])}
    <h2>Set it up in 3 steps</h2>
    <h3>1. In GestiMarket</h3>
    <p>On the shop's server device, with the administrator account: <strong>Settings → Network & mobile → Connection to Claude and ChatGPT</strong> (“AI assistant” before version 0.44). Tick “Allow an AI assistant to read the shop”, choose what it can see, then save. Internet access must be running.</p>
    <h3>2. In your assistant</h3>
    <p><strong>Claude</strong> (claude.ai or app): GestiMarket is in <strong>Claude's connector directory</strong>. Open <a href="https://claude.ai/directory/gestimarket" rel="noopener">claude.ai/directory/gestimarket</a> (or Directory, then search for “GestiMarket”), then click “Connect”.</p>
    <p>Otherwise, add it as a custom connector (Settings → Connectors → Add → custom connector). Name: GestiMarket. URL:</p>
    <p><code>{MCP_URL}</code></p>
    <p><strong>ChatGPT</strong>: adding a connector by its URL depends on your ChatGPT plan (developer mode). Use the same URL.</p>
    <h3>3. Sign in</h3>
    <p>The assistant opens GestiMarket's consent page. Sign in with the shop's GestiMarket account (e-mail or WhatsApp number), then click “Allow”. Done: ask your question.</p>
    <h2>Security and privacy</h2>
    {coches(["<strong>Only the account that owns the shop</strong> can connect an assistant. The server device checks the account on every question.",
             "<strong>Nothing is kept at Eden Dev</strong>: the gateway passes the question and answer through without storing them. It only keeps the time of the questions, for one hour, to limit their number (120 per hour).",
             "The figures asked for go to the publisher of the chosen assistant (Anthropic for Claude, OpenAI for ChatGPT), under its own rules.",
             "<strong>Each question is recorded</strong> in the shop's activity log, and GestiMarket shows the number of questions in the last 30 days.",
             "<strong>Cutting access</strong>: untick the box in GestiMarket and save, it is immediate. Also remove the connector in the assistant."])}
    <p>Answers are written by the assistant and may contain mistakes: before an important decision, check in GestiMarket. Details: <a href="/en/privacy/">privacy policy</a> and <a href="/en/terms/">terms of use</a>.</p>
    <h2>Connector tools</h2>
    <p>All read-only. The assistant picks the tool that answers your question.</p>
    <div class="tablewrap"><table class="t"><tr><th>Tool</th><th>What it reads</th></tr>
      {"".join(f"<tr><td><code>{n}</code></td><td>{en}</td></tr>" for n, _, en in OUTILS_IA)}
    </table></div>
    <h2>Price and support</h2>
    <p>Included at no extra cost in the PRO and BUSINESS plans. The assistant itself (Claude, ChatGPT) has its own free or paid plans from its publisher.</p>
    <p>Support: WhatsApp <a href="https://wa.me/{WA_NUM}" rel="noopener">{TEL_LISIBLE}</a> or <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  </div>
</section>""")

titre_fr, donnees_fr = texte_app("fr", "3-donnees.md")
titre_en, donnees_en = texte_app("en", "3-privacy.md")
ecrire("/confidentialite/", "Données personnelles et confidentialité | GestiMarket",
       "Quelles données Eden Dev reçoit pour GestiMarket, pourquoi, où elles sont et combien de temps ; les données de vos "
       "clients ; l'assistant IA ; vos droits.",
       fil=[ACCUEIL, (titre_fr, "/confidentialite/")], priorite="0.4", versions=VERSIONS_DONNEES, corps=f"""
<div class="wrap page-head">
  <h1>{html.escape(titre_fr)}</h1>
  <p>Le texte livré avec l'application GestiMarket (Paramètres → Aide, conditions et licence).</p>
</div>
<section class="block">
  <div class="wrap prose">
    {md_html(donnees_fr)}
    <p lang="en"><a href="/en/privacy/">English version</a></p>
  </div>
</section>""")
ecrire("/en/privacy/", "Privacy policy | GestiMarket",
       "What data Eden Dev receives for GestiMarket, why, where it is kept and for how long; your customers' data; the AI "
       "assistant; your rights.",
       lang="en", versions=VERSIONS_DONNEES, priorite="0.3", fil=[("Home", "/"), ("Privacy policy", "/en/privacy/")], corps=f"""
<div class="wrap page-head">
  <h1>Privacy policy</h1>
  <p>The text shipped with the GestiMarket app (Settings → Help, terms and licence). The French version prevails.</p>
</div>
<section class="block">
  <div class="wrap prose">
    <h2>{html.escape(titre_en)}</h2>
    {md_html(donnees_en, 1)}
  </div>
</section>""")

cgu_fr, licence_fr = texte_app("fr", "1-conditions.md"), texte_app("fr", "2-licence.md")
cgu_en, licence_en = texte_app("en", "1-terms.md"), texte_app("en", "2-licence.md")
ecrire("/conditions/", "Conditions d'utilisation et licence | GestiMarket",
       "Conditions générales d'utilisation et contrat de licence de GestiMarket, le logiciel de caisse et de stock d'Eden Dev.",
       fil=[ACCUEIL, ("Conditions d'utilisation", "/conditions/")], priorite="0.4", versions=VERSIONS_CONDITIONS, corps=f"""
<div class="wrap page-head">
  <h1>Conditions d'utilisation et licence</h1>
  <p>Les textes livrés avec l'application GestiMarket (Paramètres → Aide, conditions et licence). Voir aussi les <a href="/confidentialite/">données personnelles</a>.</p>
</div>
<section class="block">
  <div class="wrap prose">
    <h2>{html.escape(cgu_fr[0])}</h2>
    {md_html(cgu_fr[1], 1)}
    <h2>{html.escape(licence_fr[0])}</h2>
    {md_html(licence_fr[1], 1)}
    <p lang="en"><a href="/en/terms/">English version</a></p>
  </div>
</section>""")
ecrire("/en/terms/", "Terms of use and licence | GestiMarket",
       "Terms of use and licence agreement of GestiMarket, point-of-sale and stock software by Eden Dev.",
       lang="en", versions=VERSIONS_CONDITIONS, priorite="0.3", fil=[("Home", "/"), ("Terms of use", "/en/terms/")], corps=f"""
<div class="wrap page-head">
  <h1>Terms of use and licence</h1>
  <p>The texts shipped with the GestiMarket app (Settings → Help, terms and licence). The French version prevails. See also the <a href="/en/privacy/">privacy policy</a>.</p>
</div>
<section class="block">
  <div class="wrap prose">
    <h2>{html.escape(cgu_en[0])}</h2>
    {md_html(cgu_en[1], 1)}
    <h2>{html.escape(licence_en[0])}</h2>
    {md_html(licence_en[1], 1)}
  </div>
</section>""")

# ───────────────────────────── demande d'essai gratuit (outils/essai.py) ─────────────────────────────
# Seule page du site qui envoie des données : politique de sécurité stricte (scripts du site seulement, envoi vers la
# base d'Eden Dev seulement). Les styles en ligne restent permis (pied de page).
TETE_ESSAI = ("""<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self'; """
              """style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src https://wpuchfnyuyujdflbmqpn.supabase.co; """
              """form-action 'none'; base-uri 'none'; object-src 'none'">
<link rel="stylesheet" href="/assets/essai.css">
<script src="/assets/essai.js" defer></script>
""")
VERSIONS_ESSAI = {"fr": "/essai/", "en": "/en/trial/"}
VERSIONS_COND_ESSAI = {"fr": "/conditions-essai/", "en": "/en/trial-terms/"}
for _l, _accueil, _nom in (("fr", ACCUEIL, "Essai gratuit"), ("en", ("Home", "/"), "Free trial")):
    _t = essai.T[_l]
    ecrire(_t["chemin"], _t["titre"], _t["description"], essai.page_essai(_l), lang=_l, versions=VERSIONS_ESSAI,
           priorite="0.8" if _l == "fr" else "0.6", fil=[_accueil, (_nom, _t["chemin"])], tete=TETE_ESSAI)
    ecrire(_t["chemin_conditions"], _t["cond_titre"], _t["cond_description"], essai.page_conditions(_l), lang=_l,
           versions=VERSIONS_COND_ESSAI, priorite="0.3",
           fil=[_accueil, (_nom, _t["chemin"]), (_t["cond_h1"], _t["chemin_conditions"])])

# ───────────────────────────── en-tête de la page Télécharger (écrite à la main) ─────────────────────────────
tel_page = os.path.join(RACINE, "telecharger", "index.html")
with open(tel_page, encoding="utf-8") as f:
    t = f.read()
t = re.sub(r'<header class="top">.*?</header>', entete("/telecharger/"), t, count=1, flags=re.S)
if 'rel="canonical"' not in t:
    t = t.replace('<meta name="theme-color"', f'<link rel="canonical" href="{SITE}/telecharger/">\n'
                  f'<meta property="og:title" content="Télécharger GestiMarket">\n'
                  f'<meta property="og:image" content="{SITE}/assets/img/partage-accueil.jpg">\n'
                  f'<meta property="og:url" content="{SITE}/telecharger/">\n<meta name="theme-color"', 1)
with open(tel_page, "w", encoding="utf-8", newline="\n") as f:
    f.write(t)
PAGES.append(("/telecharger/", "0.9"))

# ───────────────────────────── autres langues (outils/langues.py) ─────────────────────────────
PAGES += langues.generer(PAGES)

# ───────────────────────────── sitemap, robots, llms.txt, IndexNow ─────────────────────────────
with open(os.path.join(RACINE, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for chemin, prio in PAGES:
        f.write(f"  <url><loc>{SITE}{chemin}</loc><lastmod>{DATE}</lastmod><priority>{prio}</priority></url>\n")
    f.write("</urlset>\n")

ROBOTS_IA = ["Googlebot", "Bingbot", "OAI-SearchBot", "ChatGPT-User", "GPTBot", "Claude-SearchBot", "Claude-User",
             "ClaudeBot", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended"]
with open(os.path.join(RACINE, "robots.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write("# gestimarket.shop : moteurs de recherche et assistants IA bienvenus.\n"
            "# Seules les pages des liens personnels (/t/) et la page d'accord de l'assistant IA (/autoriser/) restent privées.\n\n"
            "User-agent: *\nDisallow: /t/\nDisallow: /autoriser/\nAllow: /\n\n"
            "# Recherche et assistants IA (ChatGPT, Claude, Perplexity, Gemini, Apple) : tout le site public.\n")
    f.write("".join(f"User-agent: {r}\n" for r in ROBOTS_IA))
    f.write(f"Disallow: /t/\nDisallow: /autoriser/\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

GUIDES_LLMS = "\n".join(f"- [{g['h1']}]({SITE}/guides/{g['slug']}/): {g['court']}" for g in GUIDES)
LLMS = f"""# GestiMarket

> GestiMarket est un logiciel de caisse (point de vente), de gestion de stock et de plan 2D/3D du magasin, édité par Eden Dev (Mali). Il est fait pour les boutiques, supérettes, supermarchés, grossistes, pharmacies, quincailleries, magasins spécialisés, restaurants et pâtisseries d'Afrique de l'Ouest. Il fonctionne sur PC Windows et sur téléphones, tablettes et TV Android, même sans Internet.

Points clés :

- Caisse : douchette ou caméra du téléphone, tickets, écran client sur TV Android, tickets en attente.
- Paiements en caisse : espèces, Orange Money, Wave, Moov, QR code PI-SPI (BCEAO), carte, compte client, bonus de fidélité.
- Stock : alertes de rupture et de péremption, inventaire, réceptions fournisseurs (prix d'achat moyen), vente au carton ou à l'unité, déclinaisons (couleur, taille…).
- Argent de la boutique (0.48, compris dans STARTER, PRO et BUSINESS) : dépenses par type (une dépense payée d'avance est répartie sur plusieurs mois), usage de chaque sortie de caisse, compte de chaque fournisseur (dettes, paiements, avances, marchandises rendues, date à payer), bénéfice net par mois ou par année. Seul l'administrateur voit les salaires et le bénéfice. Ce n'est pas un logiciel de comptabilité : pas de bilan ni de déclaration d'impôts.
- Plan 2D et 3D du magasin : meubles à leurs dimensions, plan du bâtiment en fond, générateur de plan. Chaque produit est rangé dans un meuble, à un étage du meuble et dans une case. La recherche « Où est ce produit ? » montre le meuble sur le plan, en 3D avec le chemin, ou en visite guidée.
- Fonctionnement local : un appareil (PC, tablette ou téléphone) est le serveur de la boutique et garde les données ; les autres caisses s'y relient par le Wi-Fi ou le partage de connexion d'un téléphone, sans Internet. Les données sont gardées dans la boutique, jamais chez Eden Dev ; un assistant IA, s'il est activé par le propriétaire, reçoit seulement ce qu'il faut pour répondre.
- Assistant IA (0.41, formules PRO et BUSINESS, désactivé au départ) : connecteur MCP {MCP_URL} pour Claude, ChatGPT et les autres assistants. En lecture seule : ventes, meilleures ventes, alertes de stock, recherche de produit avec sa place dans le magasin, dettes et relevés des clients (nom et montants seulement), commandes à retirer, caisses. Connexion par le compte GestiMarket du propriétaire ; l'appareil serveur de la boutique répond lui-même, la passerelle d'Eden Dev ne garde rien.
- Sécurité : rôles (administrateur, gestionnaire, caissier), codes PIN, journal d'activité, sauvegarde automatique quotidienne, copies chiffrées par mot de passe, restauration.
- Langues du logiciel : français et anglais. Le site existe en français, en anglais (https://gestimarket.shop/en/), en arabe (https://gestimarket.shop/ar/) et en portugais (https://gestimarket.shop/pt/).
- Prix (par mois, en FCFA) : STARTER 5 000 (1 poste), PRO 18 000 (3 postes, serveur, accès par Internet, écran client), BUSINESS 50 000 (10 postes). Téléchargement gratuit, 14 jours d'essai de la formule PRO, sans frais de mise en place.
- Appareils : Windows 10 ou 11 (64 bits), Android 7 ou plus récent ; iPhone et iPad par Safari, reliés au serveur de la boutique.

## Pages

- [Accueil]({SITE}/): présentation, captures, vidéo.
- [Plan 2D et 3D]({SITE}/plan-3d/): créer le plan, relier les produits, retrouver un produit, précision de la localisation, démo en vidéo ({DUREE_3D}).
- [Tarifs]({SITE}/tarifs/): formules, essai gratuit, paiement de l'abonnement.
- [Demander un essai gratuit]({SITE}/essai/): demande et questionnaire sur la boutique, pour un essai de 14 jours préparé avec Eden Dev ; [conditions de l'essai]({SITE}/conditions-essai/). En anglais : {SITE}/en/trial/
- [Fonctionnement]({SITE}/fonctionnement/): appareils, réseau local, sans Internet, sécurité, sauvegardes.
- [Questions fréquentes]({SITE}/faq/)
- [Vidéos]({SITE}/videos/): présentation, démo du plan 2D et 3D, vente en ligne avec Sugu Eden{", démo restaurant et pâtisserie" if any(v["id"] == "restaurant" for v in VIDEOS_FR) else ""}, et les 6 vidéos d'aide pas à pas du logiciel (vente, Orange Money, compte client, caisse, produit, localiser un produit). En anglais : {SITE}/en/videos/. Chaîne YouTube : {YOUTUBE} (vidéos d'aide : https://www.youtube.com/playlist?list={AIDE_PLAYLIST['fr']} en français, https://www.youtube.com/playlist?list={AIDE_PLAYLIST['en']} en anglais)
- [Télécharger]({SITE}/telecharger/): installateur Windows et application Android, signés par Eden Dev.
- [Petite boutique]({SITE}/logiciel-caisse-boutique/)
- [Supérette et supermarché]({SITE}/logiciel-superette-supermarche/)
- [Magasin spécialisé]({SITE}/logiciel-magasin-specialise/)
- [Dépôt et grossiste]({SITE}/logiciel-gestion-depot/)
- [Restaurant et pâtisserie]({SITE}/logiciel-restaurant-patisserie/): commandes à l'avance avec acompte, plan de la salle (restaurant, fast-food, pâtisserie, bar, maquis).
- [Pays et paiements]({SITE}/pays-et-paiements/): monnaies, opérateurs de mobile money, PI-SPI, langues, abonnement depuis l'étranger.
- [Assistant IA]({SITE}/assistant-ia/): poser ses questions sur la boutique à Claude ou ChatGPT (connecteur en lecture seule). En anglais : {SITE}/en/ai-assistant/
- [Données personnelles]({SITE}/confidentialite/) et [Conditions d'utilisation]({SITE}/conditions/) ; en anglais : {SITE}/en/privacy/ et {SITE}/en/terms/
- [À propos d'Eden Dev]({SITE}/a-propos/): l'éditeur, ses engagements, les étapes récentes, les contacts.

## Guides pratiques

{GUIDES_LLMS}

## Contact

- Éditeur : Eden Dev (Mali), voir {SITE}/a-propos/
- WhatsApp et téléphone : {TEL_LISIBLE}
- E-mail : {EMAIL}
- Manuel d'utilisation (PDF) : {MANUEL}
"""
with open(os.path.join(RACINE, "llms.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write(LLMS)

with open(os.path.join(RACINE, f"{INDEXNOW_KEY}.txt"), "w", encoding="utf-8", newline="\n") as f:
    f.write(INDEXNOW_KEY)

print(f"{len(PAGES)} pages, sitemap, robots.txt, llms.txt, clé IndexNow")
for chemin, _ in PAGES:
    print(" ", SITE + chemin)
