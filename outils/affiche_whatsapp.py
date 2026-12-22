"""Affiche à imprimer : « Essai gratuit : scannez, WhatsApp s'ouvre avec le mot ESSAI » (FR page 1, EN page 2).

    python outils/affiche_whatsapp.py      → essai/GestiMarket_affiche_essai_WhatsApp.pdf

Le code QR mène à https://wa.me/22397126202?text=ESSAI (TRIAL en anglais) : le commerçant n'a qu'à toucher
« Envoyer », et le robot de demande d'essai d'Eden Dev lui pose les questions sur WhatsApp. Le code QR est calculé
par le paquet npm « qrcode » du dépôt GestiMarket (../gestimarket-src/gestimarket/node_modules, ou QRCODE_NODE_MODULES)
et dessiné en carrés vectoriels : net à toutes les tailles d'impression. PDF : PyMuPDF.
"""
import json
import os
import subprocess
from pathlib import Path

import pymupdf

RACINE = Path(__file__).resolve().parent.parent
SORTIE = RACINE / "essai" / "GestiMarket_affiche_essai_WhatsApp.pdf"
LOGO = RACINE / "assets" / "icon-512.png"
MODULES = Path(os.environ.get("QRCODE_NODE_MODULES", RACINE.parent / "gestimarket-src" / "gestimarket" / "node_modules"))
NUMERO = "22397126202"

VERT, VERT_FONCE, VERT_DOUX = (0x0F / 255, 0x6B / 255, 0x3F / 255), (0x0A / 255, 0x4A / 255, 0x2C / 255), (0xE8 / 255, 0xF4 / 255, 0xEC / 255)
ORANGE, ENCRE, GRIS = (0xF3 / 255, 0x92 / 255, 0x00 / 255), (0x1B / 255, 0x2A / 255, 0x22 / 255), (0x5D / 255, 0x6B / 255, 0x63 / 255)
BLANC = (1, 1, 1)

TEXTES = {
    "fr": dict(
        mot="ESSAI",
        sous_logo="Logiciel de caisse et de stock · Eden Dev",
        titre="Essayez GestiMarket\ngratuitement pendant 14 jours",
        etapes=["Scannez ce code avec l'appareil photo de votre téléphone.",
                "WhatsApp s'ouvre avec le mot ESSAI : touchez « Envoyer ».",
                "Répondez à une quinzaine de questions (environ 4 minutes)."],
        sans_scan="Pas de scanner ? Écrivez ESSAI sur WhatsApp au",
        points=["14 jours gratuits, sans engagement", "Fonctions de la formule PRO, sur 3 appareils",
                "Vos données restent sur vos appareils", "Aide d'Eden Dev par WhatsApp, appel vidéo ou visite"],
        pied="Aussi sur le site : gestimarket.shop/essai",
    ),
    "en": dict(
        mot="TRIAL",
        sous_logo="Point-of-sale and stock software · Eden Dev",
        titre="Try GestiMarket\nfree for 14 days",
        etapes=["Scan this code with your phone's camera.",
                "WhatsApp opens with the word TRIAL: tap “Send”.",
                "Answer about 15 short questions (about 4 minutes)."],
        sans_scan="No scanner? Write TRIAL on WhatsApp to",
        points=["14 days free, no commitment", "PRO plan features, on 3 devices", "Your data stays on your devices",
                "Help from Eden Dev by WhatsApp, video call or a visit"],
        pied="Also on the website: gestimarket.shop/en/trial",
    ),
}


def matrice(texte: str) -> tuple[int, list[int]]:
    """Carrés du code QR (correction M), calculés par le paquet npm « qrcode »."""
    code = ("const q = require('qrcode'); const m = q.create(process.argv[1], { errorCorrectionLevel: 'M' }).modules;"
            "process.stdout.write(JSON.stringify({ size: m.size, data: Array.from(m.data) }));")
    env = dict(os.environ, NODE_PATH=str(MODULES))
    r = subprocess.run(["node", "-e", code, texte], capture_output=True, text=True, env=env, check=True)
    d = json.loads(r.stdout)
    return d["size"], d["data"]


def qr(page: pymupdf.Page, x: float, y: float, cote: float, texte: str):
    taille, data = matrice(texte)
    marge = 4  # zone blanche autour du code (4 modules, comme la norme)
    m = cote / (taille + 2 * marge)
    page.draw_rect(pymupdf.Rect(x, y, x + cote, y + cote), color=None, fill=BLANC)
    forme = page.new_shape()
    for r in range(taille):
        c = 0
        while c < taille:
            if data[r * taille + c]:
                debut = c
                while c < taille and data[r * taille + c]:
                    c += 1
                x0, y0 = x + (marge + debut) * m, y + (marge + r) * m
                forme.draw_rect(pymupdf.Rect(x0, y0, x + (marge + c) * m, y0 + m))
            else:
                c += 1
    forme.finish(color=None, fill=ENCRE, width=0)
    forme.commit()


def texte(page, rect, s, taille, police="helv", couleur=ENCRE, align=0, interligne=1.2):
    rect = pymupdf.Rect(rect.x0, rect.y0, rect.x1, rect.y1 + taille)  # marge sous le texte (le haut ne bouge pas)
    reste = page.insert_textbox(rect, s, fontsize=taille, fontname=police, color=couleur, align=align, lineheight=interligne)
    if reste < 0:
        raise SystemExit(f"Texte trop long pour sa place : {s[:40]}…")


def affiche(doc: pymupdf.Document, l: str):
    t = TEXTES[l]
    page = doc.new_page(width=595.28, height=841.89)  # A4
    W, H = page.rect.width, page.rect.height
    page.insert_font(fontname="arial", fontfile="C:/Windows/Fonts/arial.ttf")
    page.insert_font(fontname="arialbd", fontfile="C:/Windows/Fonts/arialbd.ttf")

    # Bandeau du haut : logo et nom
    page.draw_rect(pymupdf.Rect(0, 0, W, 112), color=None, fill=VERT)
    page.draw_rect(pymupdf.Rect(0, 112, W, 118), color=None, fill=ORANGE)
    page.insert_image(pymupdf.Rect(40, 22, 108, 90), filename=str(LOGO))
    texte(page, pymupdf.Rect(122, 24, W - 30, 70), "GestiMarket", 30, "arialbd", BLANC)
    texte(page, pymupdf.Rect(124, 68, W - 30, 94), t["sous_logo"], 13, "arial", BLANC)

    # Titre
    texte(page, pymupdf.Rect(40, 140, W - 40, 220), t["titre"], 28, "arialbd", VERT_FONCE, align=1, interligne=1.15)

    # Code QR, encadré
    cote = 250
    x, y = (W - cote) / 2, 232
    page.draw_rect(pymupdf.Rect(x - 10, y - 10, x + cote + 10, y + cote + 10), color=VERT, fill=BLANC, width=3, radius=0.06)
    qr(page, x, y, cote, f"https://wa.me/{NUMERO}?text={t['mot']}")

    # Étapes
    y = 512
    for n, etape in enumerate(t["etapes"], 1):
        page.draw_circle(pymupdf.Point(66, y + 9), 11, color=None, fill=ORANGE)
        texte(page, pymupdf.Rect(55, y + 1, 77, y + 19), str(n), 13, "arialbd", BLANC, align=1)
        texte(page, pymupdf.Rect(88, y, W - 40, y + 22), etape, 14, "arial", ENCRE)
        y += 30

    # Sans scanner
    texte(page, pymupdf.Rect(40, y + 8, W - 40, y + 26), t["sans_scan"], 13, "arial", GRIS, align=1)
    texte(page, pymupdf.Rect(40, y + 28, W - 40, y + 58), "+223 97 12 62 02", 24, "arialbd", VERT_FONCE, align=1)

    # Ce que l'essai donne
    y += 74
    page.draw_rect(pymupdf.Rect(40, y, W - 40, y + 96), color=None, fill=VERT_DOUX, radius=0.08)
    for k, p in enumerate(t["points"]):
        cx = 58 + (k % 2) * ((W - 80) / 2)
        cy = y + 22 + (k // 2) * 38
        page.draw_circle(pymupdf.Point(cx, cy + 6), 5, color=None, fill=VERT)
        texte(page, pymupdf.Rect(cx + 12, cy - 3, cx + (W - 80) / 2 - 16, cy + 30), p, 11.5, "arial", ENCRE, interligne=1.15)

    # Pied
    page.draw_rect(pymupdf.Rect(0, H - 44, W, H), color=None, fill=VERT_FONCE)
    texte(page, pymupdf.Rect(30, H - 32, W - 30, H - 12), t["pied"], 12.5, "arialbd", BLANC, align=1)


def main():
    doc = pymupdf.open()
    for l in ("fr", "en"):
        affiche(doc, l)
    doc.set_metadata({"title": "GestiMarket : essai gratuit par WhatsApp / free trial on WhatsApp", "author": "Eden Dev",
                      "subject": "Affiche à imprimer"})
    SORTIE.parent.mkdir(exist_ok=True)
    doc.subset_fonts()
    doc.save(SORTIE, garbage=4, deflate=True)
    print(SORTIE, SORTIE.stat().st_size, "octets")


if __name__ == "__main__":
    main()
