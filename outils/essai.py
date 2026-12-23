"""Demande d'essai gratuit et questionnaire sur la boutique : contenu en français et en anglais, et pages du site.

Source unique de trois supports :
  - la page /essai/ (et /en/trial/), écrite par generer_site.py avec page_essai() ;
  - la page /conditions-essai/ (et /en/trial-terms/), avec page_conditions() ;
  - le Word et le PDF à remplir (gestion market/fiche_essai/generer_word.py lit ce fichier).

Les réponses envoyées par le site gardent les libellés français (value des cases, data-fr des questions) : la Console
Eden Dev affiche toujours la fiche en français, quelle que soit la langue de la page. Le script assets/essai.js
lit ces repères ; la base les reçoit par gm_essai_envoyer (supabase/gestimarket_demandes_essai.sql).

Règle : n'annoncer que ce que GestiMarket fait vraiment. L'essai : 14 jours, formule PRO, 3 appareils, sans accès
depuis Internet (gm_config trial_days et trial_plan, TRIAL_FEATURES de gm-license).
"""
import html
import json

VERSION_CONDITIONS = "2026-12-21"  # conditions de l'essai (la base garde aussi cette version : gm_essai_envoyer)
WHATSAPP = "+223 97 12 62 02"
EMAIL = "edendev.gestimarket@gmail.com"


def o(fr, en, bloc=None, autre=False):
    return dict(fr=fr, en=en, bloc=bloc, autre=autre)


def q(id, fr, en, kind="texte", options=(), req=False, modele=None, type="text", auto=None):
    """kind : texte (une ligne), long (plusieurs lignes), un (un seul choix), plusieurs (cases à cocher)."""
    return dict(id=id, fr=fr, en=en, kind=kind, options=list(options), req=req, modele=modele, type=type, auto=auto)


OUI_NON = [o("Oui", "Yes"), o("Non", "No")]
JE_VOUDRAIS = OUI_NON + [o("Je voudrais", "I would like to")]
FREQ = [o("Souvent", "Often"), o("Parfois", "Sometimes"), o("Jamais", "Never")]
AUTRE = o("Autre", "Other", autre=True)

# ───────────────────────────── Partie 1 : la demande ─────────────────────────────
PARTIE1 = [
    ("vous", "Vous", "You", [
        q("nom", "Nom et prénom", "Full name", req=True, auto="name"),
        q("fonction", "Fonction", "Your role", "un", [o("Propriétaire", "Owner"), o("Gérant(e)", "Manager"), AUTRE]),
        q("whatsapp", "Téléphone WhatsApp", "WhatsApp number", req=True, type="tel", auto="tel", modele="+223 …"),
        q("telephone", "Autre téléphone", "Other phone", type="tel"),
        q("email", "Adresse e-mail (pour créer le compte de la boutique)", "E-mail address (to create the shop account)",
          type="email", auto="email"),
        q("langue", "Langue souhaitée pour le logiciel", "Preferred language for the software", "un",
          [o("Français", "French"), o("Anglais", "English")]),
    ]),
    ("boutique", "Votre boutique", "Your shop", [
        q("boutique", "Nom de la boutique", "Shop name", req=True, auto="organization"),
        q("pays", "Pays", "Country", req=True, auto="country-name", modele="Mali"),
        q("ville", "Ville", "City", req=True, auto="address-level2"),
        q("quartier", "Quartier et repère", "District and landmark"),
        q("points", "Nombre de points de vente", "Number of shops", "un", [o("1", "1"), o("2", "2"), o("3 ou plus", "3 or more")]),
    ]),
    ("essai", "Votre essai", "Your trial", [
        q("demarrage", "Comment voulez-vous commencer ?", "How would you like to start?", "un", [
            o("J'installe seul(e) avec le guide", "I install it myself with the guide"),
            o("Eden Dev m'aide par WhatsApp ou appel vidéo", "Eden Dev helps me by WhatsApp or video call"),
            o("Eden Dev vient dans la boutique", "Eden Dev comes to the shop")]),
        q("date_souhaitee", "Date souhaitée pour commencer", "Preferred start date", type="date"),
        q("joignable", "Jours et heures où l'on peut vous joindre", "Days and times we can reach you"),
        q("connu", "Comment avez-vous connu GestiMarket ?", "How did you hear about GestiMarket?", "plusieurs", [
            o("Site gestimarket.shop", "The gestimarket.shop website"), o("YouTube", "YouTube"), o("TikTok", "TikTok"),
            o("WhatsApp", "WhatsApp"), o("Un proche ou un client", "A friend or a customer"), AUTRE]),
    ]),
]

# ───────────────────────────── Partie 2 : le questionnaire ─────────────────────────────
TYPES = [  # (famille fr, famille en, options) ; bloc = questions du métier à montrer
    ("Alimentation", "Food", [
        o("Boutique de quartier", "Neighbourhood shop"), o("Supérette", "Mini-market"),
        o("Supermarché / hypermarché", "Supermarket / hypermarket"), o("Magasin de commerce général", "General store"),
        o("Grossiste / demi-grossiste", "Wholesaler / semi-wholesaler", "grossiste"),
        o("Fruits et légumes", "Fruit and vegetables", "frais"), o("Boucherie / poissonnerie", "Butcher / fishmonger", "frais"),
        o("Kiosque / boutique de station-service", "Kiosk / petrol-station shop")]),
    ("Restauration", "Food service", [
        o("Restaurant / fast-food", "Restaurant / fast food", "restaurant"),
        o("Boulangerie / pâtisserie", "Bakery / pastry shop", "patisserie"),
        o("Bar / maquis / café", "Bar / maquis / café", "restaurant"), o("Traiteur / cantine", "Caterer / canteen", "restaurant"),
        o("Snack / jus / glacier", "Snack bar / juice / ice cream", "restaurant")]),
    ("Mode et beauté", "Fashion and beauty", [
        o("Vêtements et chaussures", "Clothes and shoes", "mode"), o("Cosmétiques / parfumerie", "Cosmetics / perfume", "mode"),
        o("Bijoux / accessoires", "Jewellery / accessories", "mode"),
        o("Salon de coiffure / esthétique", "Hair or beauty salon", "services")]),
    ("Santé et animaux", "Health and animals", [
        o("Pharmacie / parapharmacie", "Pharmacy / health shop", "pharmacie"),
        o("Agro-vétérinaire / animalerie", "Agro-veterinary / pet shop", "pharmacie")]),
    ("Équipement", "Equipment", [
        o("Quincaillerie", "Hardware", "quincaillerie"), o("Matériaux de construction", "Building materials", "quincaillerie"),
        o("Électronique / électroménager", "Electronics / home appliances", "electronique"),
        o("Téléphonie et accessoires", "Phones and accessories", "electronique"),
        o("Pièces auto / moto", "Car and motorbike parts", "quincaillerie"),
        o("Meubles / décoration", "Furniture / decoration", "quincaillerie")]),
    ("Bureau et école", "Office and school", [
        o("Librairie / papeterie", "Bookshop / stationery", "librairie"),
        o("Imprimerie / photocopie", "Printing / photocopying", "librairie")]),
    ("Services", "Services", [
        o("Garage / atelier de réparation", "Garage / repair workshop", "services"), o("Couture", "Tailoring", "services"),
        o("Location (matériel, véhicules)", "Rental (equipment, vehicles)", "services"),
        o("Hôtel / auberge", "Hotel / guesthouse", "services")]),
    ("Autre", "Other", [o("Autre", "Other", "services", autre=True)]),
]

BOUTIQUE = [
    q("ouverte", "Depuis quand la boutique est-elle ouverte ?", "Since when has the shop been open?"),
    q("personnes", "Nombre de personnes qui y travaillent (vous compris)", "Number of people working there (including you)"),
    q("caisses", "Caisses qui encaissent en même temps aux heures de pointe", "Tills taking payments at the same time at peak hours",
      "un", [o("1", "1"), o("2", "2"), o("3", "3"), o("4 ou plus", "4 or more")]),
    q("horaires", "Jours et heures d'ouverture", "Opening days and hours"),
    q("taille", "Taille de la boutique", "Size of the shop", "un",
      [o("Moins de 30 m²", "Under 30 m²"), o("De 30 à 100 m²", "30 to 100 m²"), o("Plus de 100 m²", "Over 100 m²")]),
    q("reserve", "Avez-vous une réserve ou un dépôt ?", "Do you have a storeroom or a depot?", "un",
      [o("Non", "No"), o("Oui, dans la boutique", "Yes, in the shop"), o("Oui, ailleurs", "Yes, somewhere else")]),
]

METIERS = [  # (bloc, titre fr, titre en, questions)
    ("restaurant", "Restaurant, fast-food, bar, maquis, café, traiteur", "Restaurant, fast food, bar, maquis, café, caterer", [
        q("resto_service", "Type de service", "Type of service", "plusieurs",
          [o("À table", "At the table"), o("Au comptoir", "At the counter"), o("À emporter", "Takeaway"), o("Livraison", "Delivery")]),
        q("resto_tables", "Nombre de tables et de places assises", "Number of tables and seats",
          modele=("Tables : ……   Places : ……", "Tables: ……   Seats: ……")),
        q("resto_cuisine", "Comment les commandes arrivent-elles en cuisine ?", "How do orders reach the kitchen?", "plusieurs",
          [o("À l'oral", "Spoken"), o("Sur un bon papier", "On a paper slip"), o("Sur un écran", "On a screen")]),
        q("resto_carte", "Nombre de plats et de boissons à la carte", "Number of dishes and drinks on the menu"),
        q("resto_menus", "Proposez-vous des menus ou des formules ?", "Do you offer set menus or meal deals?", "un", OUI_NON),
        q("resto_options", "Les plats ont-ils des options (taille, accompagnement, sans piment) ?",
          "Do dishes have options (size, side dish, no chilli)?", "un", OUI_NON),
        q("resto_ingredients", "Suivez-vous les ingrédients utilisés par plat ?", "Do you track the ingredients used per dish?", "un",
          JE_VOUDRAIS),
        q("resto_paiement", "Le client paie", "The customer pays", "plusieurs",
          [o("En commandant", "When ordering"), o("À la fin du repas", "At the end of the meal")]),
        q("resto_serveurs", "Les serveurs prennent-ils les commandes sur un téléphone ?", "Do waiters take orders on a phone?", "un",
          JE_VOUDRAIS),
        q("resto_livraison", "Livraison", "Delivery", "plusieurs",
          [o("Vos livreurs", "Your own riders"), o("Une application de livraison", "A delivery app"),
           o("Pas de livraison", "No delivery")]),
    ]),
    ("patisserie", "Boulangerie, pâtisserie", "Bakery, pastry shop", [
        q("pat_fabrique", "Fabriquez-vous sur place ?", "Do you bake on site?", "un", [o("Oui", "Yes"), o("Non, nous revendons", "No, we resell")]),
        q("pat_produits", "Nombre de produits fabriqués chaque jour (environ)", "Number of items made each day (about)"),
        q("pat_gateaux", "Commandes de gâteaux à l'avance (anniversaires, mariages, baptêmes)",
          "Cakes ordered in advance (birthdays, weddings, naming ceremonies)", "un", FREQ),
        q("pat_vente", "Vente", "Sold", "un", [o("À la pièce", "By the piece"), o("Au poids", "By weight"), o("Les deux", "Both")]),
        q("pat_invendus", "Que deviennent les invendus du jour ?", "What happens to the day's unsold items?", "plusieurs",
          [o("Revendus moins cher le lendemain", "Sold cheaper the next day"), o("Donnés", "Given away"), o("Jetés", "Thrown away")]),
        q("pat_matieres", "Suivez-vous les matières premières (farine, sucre, beurre) ?",
          "Do you track raw materials (flour, sugar, butter)?", "un", JE_VOUDRAIS),
    ]),
    ("pharmacie", "Pharmacie, parapharmacie, agro-vétérinaire", "Pharmacy, health shop, agro-veterinary", [
        q("pha_lots", "Suivez-vous les lots et les dates de péremption ?", "Do you track batches and expiry dates?", "un", JE_VOUDRAIS),
        q("pha_unite", "Vendez-vous à l'unité (plaquette) et à la boîte ?", "Do you sell by the unit (strip) and by the box?", "un", OUI_NON),
        q("pha_ordonnance", "Ventes sur ordonnance", "Sales on prescription", "un", OUI_NON),
        q("pha_tiers", "Tiers payant (AMO, assurances, mutuelles)", "Third-party payment (AMO, insurers, mutual funds)", "un", OUI_NON),
    ]),
    ("grossiste", "Grossiste, demi-grossiste", "Wholesaler, semi-wholesaler", [
        q("gro_prix", "Avez-vous plusieurs prix (détail, demi-gros, gros) ?", "Do you have several prices (retail, semi-wholesale, wholesale)?",
          "un", OUI_NON),
        q("gro_unites", "Unités de vente", "Units sold", "plusieurs",
          [o("Pièce", "Piece"), o("Carton", "Carton"), o("Sac", "Bag"), o("Palette", "Pallet"), AUTRE]),
        q("gro_credit", "Vos clients revendeurs achètent-ils à crédit ?", "Do your reseller customers buy on credit?", "un", FREQ),
        q("gro_bons", "Faites-vous des bons de livraison ou des factures ?", "Do you issue delivery notes or invoices?", "un", OUI_NON),
        q("gro_livraison", "Livrez-vous vos clients ?", "Do you deliver to your customers?", "un", OUI_NON),
    ]),
    ("mode", "Vêtements, chaussures, cosmétiques, bijoux", "Clothes, shoes, cosmetics, jewellery", [
        q("mod_tailles", "Vos articles ont-ils des tailles, pointures ou couleurs ?", "Do your items come in sizes or colours?", "un", OUI_NON),
        q("mod_retours", "Acceptez-vous les retours ou les échanges ?", "Do you accept returns or exchanges?", "un", OUI_NON),
        q("mod_reseaux", "Vendez-vous aussi sur WhatsApp, Facebook, Instagram ou TikTok ?",
          "Do you also sell on WhatsApp, Facebook, Instagram or TikTok?", "un", OUI_NON),
        q("mod_arrivages", "Nouvelles collections ou arrivages", "New collections or deliveries", "un",
          [o("Chaque semaine", "Every week"), o("Chaque mois", "Every month"), o("Rarement", "Rarely")]),
    ]),
    ("electronique", "Téléphonie, électronique, électroménager", "Phones, electronics, home appliances", [
        q("ele_serie", "Notez-vous les numéros de série ou les IMEI ?", "Do you record serial numbers or IMEIs?", "un", JE_VOUDRAIS),
        q("ele_garantie", "Donnez-vous une garantie ?", "Do you give a warranty?", "un", OUI_NON),
        q("ele_reparations", "Faites-vous des réparations ?", "Do you do repairs?", "un", OUI_NON),
        q("ele_credit", "Vendez-vous du crédit téléphonique ou faites-vous des transferts d'argent ?",
          "Do you sell airtime or do money transfers?", "un", OUI_NON),
    ]),
    ("quincaillerie", "Quincaillerie, matériaux, pièces auto et moto, meubles",
     "Hardware, building materials, car and motorbike parts, furniture", [
        q("qui_unites", "Unités de vente", "Units sold", "plusieurs",
          [o("Pièce", "Piece"), o("Mètre", "Metre"), o("Kilo", "Kilo"), o("Sac", "Bag"), o("Tonne", "Tonne"), AUTRE]),
        q("qui_vehicule", "Pièces auto ou moto : cherchez-vous par marque et modèle de véhicule ?",
          "Car or motorbike parts: do you search by vehicle make and model?", "un", OUI_NON),
        q("qui_devis", "Faites-vous des devis et des factures pour des entreprises ?", "Do you make quotes and invoices for companies?",
          "un", OUI_NON),
        q("qui_chantiers", "Livrez-vous sur les chantiers ?", "Do you deliver to building sites?", "un", OUI_NON),
    ]),
    ("frais", "Boucherie, poissonnerie, fruits et légumes", "Butcher, fishmonger, fruit and vegetables", [
        q("fra_poids", "Vendez-vous au poids ?", "Do you sell by weight?", "un", OUI_NON),
        q("fra_balance", "Avez-vous une balance électronique ?", "Do you have electronic scales?", "un", OUI_NON),
        q("fra_pertes", "Les pertes (produits abîmés) sont-elles importantes ?", "Are losses (spoiled goods) significant?", "un", OUI_NON),
    ]),
    ("librairie", "Librairie, papeterie, imprimerie", "Bookshop, stationery, printing", [
        q("lib_rentree", "La rentrée scolaire est-elle votre grosse période ?", "Is back-to-school your busiest time?", "un", OUI_NON),
        q("lib_listes", "Préparez-vous des listes de fournitures pour les écoles ?", "Do you prepare school supply lists?", "un", OUI_NON),
        q("lib_services", "Vendez-vous des services (photocopie, impression, reliure) ?",
          "Do you sell services (photocopying, printing, binding)?", "un", OUI_NON),
    ]),
    ("services", "Services : coiffure, couture, garage, location, hôtel", "Services: hair, tailoring, garage, rental, hotel", [
        q("ser_vend", "Que vendez-vous surtout ?", "What do you mostly sell?", "un",
          [o("Des services", "Services"), o("Des produits", "Products"), o("Les deux", "Both")]),
        q("ser_rdv", "Travaillez-vous sur rendez-vous ou sur réservation ?", "Do you work by appointment or booking?", "un", OUI_NON),
        q("ser_acompte", "Prenez-vous un acompte ou une caution ?", "Do you take a deposit?", "un", OUI_NON),
        q("ser_activite", "Décrivez votre activité en quelques mots", "Describe your business in a few words", "long"),
    ]),
]

PRODUITS = [
    q("articles", "Nombre d'articles différents en vente (environ)", "Number of different items for sale (about)", "un",
      [o("Moins de 100", "Under 100"), o("100 à 500", "100 to 500"), o("500 à 2 000", "500 to 2,000"),
       o("Plus de 2 000", "Over 2,000")]),
    q("codes_barres", "Vos produits ont-ils un code-barres ?", "Do your products have a barcode?", "un",
      [o("Presque tous", "Almost all"), o("Une partie", "Some"), o("Aucun", "None")]),
    q("suivi_stock", "Comment suivez-vous le stock aujourd'hui ?", "How do you track stock today?", "plusieurs",
      [o("Cahier", "Notebook"), o("Excel", "Excel"), o("Un autre logiciel", "Another software", autre=True), o("Pas de suivi", "No tracking")]),
    q("liste_prix", "Avez-vous déjà une liste de vos produits avec leurs prix ?", "Do you already have a list of your products with prices?",
      "un", [o("Oui, dans Excel", "Yes, in Excel"), o("Oui, sur papier", "Yes, on paper"), o("Non", "No")]),
    q("detail_carton", "Vendez-vous au détail et au carton (ou au paquet) ?", "Do you sell by the unit and by the carton (or pack)?",
      "un", OUI_NON),
    q("poids_metre", "Vendez-vous au poids ou au mètre ?", "Do you sell by weight or by the metre?", "un", OUI_NON),
    q("tailles", "Vos articles ont-ils des tailles ou des couleurs ?", "Do your items come in sizes or colours?", "un", OUI_NON),
    q("date_limite", "Avez-vous des produits avec une date limite ?", "Do you have products with an expiry date?", "un", OUI_NON),
    q("fournisseurs", "Nombre de fournisseurs habituels", "Number of regular suppliers"),
    q("credit_fournisseurs", "Achetez-vous à crédit chez vos fournisseurs ?", "Do you buy on credit from your suppliers?", "un", FREQ),
    q("pertes", "Que perdez-vous le plus aujourd'hui ?", "What do you lose most today?", "plusieurs",
      [o("Ruptures de stock", "Running out of stock"), o("Vols ou pertes", "Theft or losses"), o("Produits périmés", "Expired products"),
       o("Erreurs de caisse", "Till mistakes"), AUTRE]),
]

VENTES = [
    q("ventes_jour", "Nombre de ventes par jour (environ)", "Number of sales per day (about)", "un",
      [o("Moins de 30", "Under 30"), o("30 à 100", "30 to 100"), o("100 à 300", "100 to 300"), o("Plus de 300", "Over 300")]),
    q("paiements", "Comment vos clients paient-ils ?", "How do your customers pay?", "plusieurs",
      [o("Espèces", "Cash"), o("Orange Money", "Orange Money"), o("Moov Money", "Moov Money"), o("Wave", "Wave"),
       o("Carte bancaire", "Bank card"), o("Virement", "Bank transfer"), AUTRE]),
    q("credit", "Vendez-vous à crédit (carnet de dettes) ?", "Do you sell on credit (debt book)?", "un", FREQ),
    q("avances", "Des clients vous laissent-ils de l'argent d'avance ?", "Do customers leave money with you in advance?", "un", OUI_NON),
    q("fideles", "Avez-vous des clients fidèles à récompenser ?", "Do you have loyal customers to reward?", "un",
      [o("Oui", "Yes"), o("Non", "No"), o("Peut-être", "Maybe")]),
    q("commandes", "Prenez-vous des commandes à l'avance (avec acompte) ?", "Do you take advance orders (with a deposit)?", "un", OUI_NON),
    q("remises", "Faites-vous des remises ou des promotions ?", "Do you give discounts or run promotions?", "un", FREQ),
    q("ticket", "Donnez-vous un ticket de caisse ?", "Do you give a receipt?", "un",
      [o("Toujours", "Always"), o("Si le client le demande", "If the customer asks"), o("Jamais", "Never")]),
    q("ecran_client", "Le client doit-il voir le prix et le total sur un écran ?", "Should the customer see prices and the total on a screen?",
      "un", OUI_NON),
    q("caisse_soir", "Comptez-vous la caisse chaque soir ?", "Do you count the till every evening?", "un",
      [o("Oui", "Yes"), o("Non", "No"), o("Parfois", "Sometimes")]),
]

APPAREILS_INTRO = (
    "GestiMarket marche sur ordinateur, tablette et téléphone. L'appareil qui garde les données de la boutique "
    "(le « serveur ») peut être un ordinateur, une tablette ou un téléphone Android.",
    "GestiMarket runs on computers, tablets and phones. The device that keeps the shop's data (the “server”) can be a "
    "computer, a tablet or an Android phone.")
APPAREILS = [  # (id, fr, en) : nombre d'appareils de chaque sorte
    ("app_windows", "Ordinateur Windows", "Windows computer"), ("app_mac", "Ordinateur Mac", "Mac computer"),
    ("app_tablette", "Tablette Android", "Android tablet"), ("app_android", "Téléphone Android", "Android phone"),
    ("app_iphone", "iPhone ou iPad", "iPhone or iPad"),
    ("app_ecran", "Télévision ou écran (pour montrer les prix au client)", "TV or screen (to show prices to the customer)"),
    ("app_imprimante", "Imprimante à tickets", "Receipt printer"),
    ("app_douchette", "Lecteur de code-barres (douchette)", "Barcode scanner"), ("app_tiroir", "Tiroir-caisse", "Cash drawer"),
]
RESEAU = [
    q("allume", "Quel appareil peut rester allumé toute la journée dans la boutique ?",
      "Which device can stay on all day in the shop?", "un",
      [o("Un ordinateur", "A computer"), o("Une tablette", "A tablet"), o("Un téléphone", "A phone"), o("Aucun", "None")]),
    q("internet", "Internet dans la boutique", "Internet in the shop", "plusieurs",
      [o("Box ou Wi-Fi", "Router or Wi-Fi"), o("4G d'un téléphone", "A phone's 4G"), o("Pas d'Internet", "No Internet")]),
    q("coupures_internet", "Internet coupe-t-il souvent ?", "Does the Internet often cut out?", "un",
      [o("Souvent", "Often"), o("Parfois", "Sometimes"), o("Rarement", "Rarely")]),
    q("coupures_courant", "Coupures d'électricité", "Power cuts", "un",
      [o("Chaque jour", "Every day"), o("Chaque semaine", "Every week"), o("Rarement", "Rarely")]),
    q("onduleur", "Avez-vous un onduleur, une batterie ou un groupe ?", "Do you have a UPS, a battery or a generator?", "un", OUI_NON),
    q("materiel", "Prêt(e) à acheter du matériel si besoin ?", "Ready to buy equipment if needed?", "un",
      [o("Oui", "Yes"), o("Non", "No"), o("Selon le prix", "Depending on the price")]),
]

PERSONNEL = [
    q("utilisateurs", "Combien de personnes utiliseront le logiciel ?", "How many people will use the software?",
      modele=("Caissiers : ……   Gestionnaires : ……   Autres : ……", "Cashiers: ……   Managers: ……   Others: ……")),
    q("change_prix", "Qui doit pouvoir changer les prix ?", "Who should be able to change prices?", "un",
      [o("Moi seul(e)", "Only me"), o("Le gérant", "The manager"), o("Tout le monde", "Everyone")]),
    q("voit_benefices", "Qui doit voir les bénéfices et les rapports ?", "Who should see profits and reports?", "plusieurs",
      [o("Moi seul(e)", "Only me"), o("Le gérant", "The manager"), AUTRE]),
    q("absent", "Êtes-vous souvent absent(e) de la boutique ?", "Are you often away from the shop?", "un", OUI_NON),
    q("distance", "Voulez-vous suivre vos ventes depuis chez vous, sur votre téléphone ?",
      "Do you want to follow your sales from home, on your phone?", "un", OUI_NON),
    q("employes", "Vos employés savent-ils utiliser un téléphone ou un ordinateur ?", "Can your staff use a phone or a computer?", "un",
      [o("Oui", "Yes"), o("Un peu", "A little"), o("Non", "No")]),
    q("formation", "Faut-il une formation pour l'équipe ?", "Does the team need training?", "un", OUI_NON),
]

FONCTIONS = [  # fonctions qui existent vraiment dans GestiMarket
    o("Caisse rapide avec code-barres et ticket", "Fast till with barcodes and receipts"),
    o("Stock à jour et alertes avant la rupture", "Up-to-date stock and alerts before running out"),
    o("Clients à crédit : dettes, versements, relevés", "Customers on credit: debts, payments, statements"),
    o("Carte de fidélité avec QR code, étoiles et bonus", "Loyalty card with QR code, stars and bonus"),
    o("Écran ou télévision qui montre le total au client", "Screen or TV showing the total to the customer"),
    o("Plan de la boutique en 2D et 3D, pour retrouver un produit", "2D and 3D shop plan, to find a product"),
    o("Restaurant ou pâtisserie : plan de salle avec tables et chaises", "Restaurant or bakery: floor plan with tables and chairs"),
    o("Commandes à l'avance avec acompte", "Advance orders with a deposit"),
    o("Plusieurs caisses, tablettes ou téléphones ensemble", "Several tills, tablets or phones together"),
    o("Suivre la boutique depuis son téléphone, par Internet", "Follow the shop from your phone, over the Internet"),
    o("Vendre aussi sur Sugu Eden, la place de marché d'Eden Dev", "Also sell on Sugu Eden, Eden Dev's marketplace"),
    o("Poser des questions sur ses ventes à un assistant IA (Claude)", "Ask an AI assistant (Claude) about your sales"),
    o("Rapports : ventes, bénéfices, meilleurs produits, caisse du soir",
      "Reports: sales, profits, best sellers, end-of-day cash"),
]
BESOINS = [
    q("probleme_1", "Problème 1", "Problem 1"), q("probleme_2", "Problème 2", "Problem 2"), q("probleme_3", "Problème 3", "Problem 3"),
    q("succes", "À la fin des 14 jours, l'essai sera réussi si :", "At the end of the 14 days, the trial will be a success if:", "long"),
    q("autre_chose", "Autre chose à nous dire", "Anything else to tell us", "long"),
]

FORMULES_INTRO = (
    "Après l'essai, vous choisissez une formule. Sans formule, le logiciel reste ouvert en consultation, et vos données "
    "sont gardées.",
    "After the trial, you choose a plan. Without a plan, the software stays open in read-only mode, and your data is kept.")
FORMULES = [  # gm_plans (Supabase), FCFA par mois
    ("STARTER", "5 000 F CFA", "1", "Vendre et gérer le stock sur un seul appareil", "Sell and manage stock on one device"),
    ("PRO", "18 000 F CFA", "3",
     "STARTER + plusieurs appareils ensemble, accès depuis Internet, écran client, votre logo, carte de fidélité, Sugu Eden",
     "STARTER + several devices together, access over the Internet, customer screen, your logo, loyalty card, Sugu Eden"),
    ("BUSINESS", "50 000 F CFA", "10", "Tout PRO, pour 10 appareils", "Everything in PRO, for 10 devices"),
]
BUDGET = [
    q("formule", "Quelle formule vous semble la bonne ?", "Which plan seems right for you?", "un",
      [o("STARTER", "STARTER"), o("PRO", "PRO"), o("BUSINESS", "BUSINESS"), o("Je ne sais pas encore", "I don't know yet")]),
    q("budget", "Budget par mois pour le logiciel", "Monthly budget for the software", "un",
      [o("Moins de 5 000 F", "Under 5,000 F"), o("5 000 à 20 000 F", "5,000 to 20,000 F"), o("Plus de 20 000 F", "Over 20,000 F")]),
    q("payer_par", "Comment préférez-vous payer ?", "How would you rather pay?", "plusieurs",
      [o("Orange Money", "Orange Money"), o("Moov Money", "Moov Money"), o("Wave", "Wave"),
       o("Carte de bon GestiMarket", "GestiMarket voucher card")]),
    q("rythme", "Vous préférez payer…", "You would rather pay…", "un",
      [o("Chaque mois", "Every month"), o("Plusieurs mois d'avance", "Several months in advance")]),
]

# ───────────────────────────── Partie 3 : conditions et accord ─────────────────────────────
CONDITIONS = [
    ("L'essai est gratuit et dure 14 jours à partir de la première installation. Il ne crée aucune obligation d'achat.",
     "The trial is free and lasts 14 days from the first installation. It creates no obligation to buy."),
    ("Pendant l'essai, le logiciel offre les fonctions de la formule PRO sur 3 appareils au plus, sans l'accès depuis Internet.",
     "During the trial, the software offers the features of the PRO plan on up to 3 devices, without access over the Internet."),
    ("Les données de la boutique (ventes, stock, clients) restent sur les appareils de la boutique. Eden Dev ne les reçoit pas.",
     "The shop's data (sales, stock, customers) stays on the shop's devices. Eden Dev does not receive it."),
    ("À la fin de l'essai, la boutique choisit une formule payante ou garde le logiciel en consultation seule. Ses données ne "
     "sont pas effacées.",
     "At the end of the trial, the shop chooses a paid plan or keeps the software in read-only mode. Its data is not deleted."),
    ("Eden Dev accompagne l'installation et répond aux questions par WhatsApp, par téléphone ou par e-mail.",
     "Eden Dev helps with the installation and answers questions by WhatsApp, phone or e-mail."),
    ("L'utilisation du logiciel suit les Conditions d'utilisation et la Politique de confidentialité de GestiMarket, publiées "
     "sur gestimarket.shop/conditions et gestimarket.shop/confidentialite.",
     "Use of the software follows GestiMarket's Terms of use and Privacy policy, published at gestimarket.shop/en/terms and "
     "gestimarket.shop/en/privacy."),
]
DONNEES_DEMANDE = (
    "Les réponses de ce formulaire servent seulement à préparer et suivre votre essai. Elles sont gardées par Eden Dev "
    "(Supabase, Union européenne) pendant 12 mois, ou tant que la boutique est abonnée si l'essai aboutit, et ne sont "
    "partagées avec aucune autre société. Vous pouvez demander à les voir, les corriger ou les effacer.",
    "The answers in this form are only used to prepare and follow up your trial. Eden Dev keeps them (Supabase, European "
    "Union) for 12 months, or for as long as the shop subscribes if the trial succeeds, and shares them with no other "
    "company. You can ask to see, correct or delete them.")
ACCORDS = [  # (id, fr, en) : les trois cases obligatoires
    ("essai", "J'ai lu et j'accepte les conditions de l'essai gratuit.", "I have read and accept the free trial terms."),
    ("conditions", "J'ai lu et j'accepte les Conditions d'utilisation et la Politique de confidentialité de GestiMarket.",
     "I have read and accept GestiMarket's Terms of use and Privacy policy."),
    ("contact", "J'accepte qu'Eden Dev me contacte par WhatsApp, par téléphone ou par e-mail au sujet de cet essai.",
     "I agree that Eden Dev may contact me by WhatsApp, phone or e-mail about this trial."),
]

# ───────────────────────────── Textes de la page ─────────────────────────────
T = {
    "fr": dict(
        chemin="/essai/", chemin_conditions="/conditions-essai/", chemin_cgu="/conditions/", chemin_donnees="/confidentialite/",
        titre="Essai gratuit de GestiMarket : demande et questionnaire | Eden Dev",
        description=("Demandez un essai gratuit de 14 jours de GestiMarket, le logiciel de caisse et de stock d'Eden Dev : "
                     "quelques questions sur votre boutique, et Eden Dev prépare l'essai avec vous."),
        h1="Essai gratuit de 14 jours",
        lead=("Répondez à quelques questions sur votre boutique : Eden Dev prépare l'essai pour votre métier, puis vous "
              "appelle pour l'installer avec vous. Environ 10 minutes."),
        points=["14 jours gratuits, sans engagement", "Fonctions de la formule PRO, sur 3 appareils",
                "Vos données restent sur vos appareils", "Aide d'Eden Dev par WhatsApp, appel vidéo ou visite"],
        wa_texte=("Plus rapide : écrivez ESSAI sur WhatsApp au +223 97 12 62 02. Un robot vous pose une quinzaine de questions, "
                  "avec des boutons à toucher : environ 4 minutes. Écrivez depuis votre téléphone : sur un ordinateur, "
                  "WhatsApp ne transmet pas toujours le message au robot."),
        wa_bouton="Remplir sur WhatsApp", wa_mot="ESSAI",
        wa_affiche="Affiche à imprimer avec le code QR",
        papier="Vous préférez le papier ?",
        papier_liens='Téléchargez le formulaire <a href="/essai/GestiMarket_demande_essai_questionnaire.docx">Word à remplir</a> ou '
                     '<a href="/essai/GestiMarket_demande_essai_questionnaire.pdf">PDF à imprimer</a>, puis renvoyez-le par '
                     'WhatsApp au <a href="https://wa.me/22397126202" rel="noopener">+223 97 12 62 02</a>.',
        seul=('Vous pouvez aussi <a href="/telecharger/">télécharger GestiMarket</a> et commencer l\'essai seul, tout de suite '
              ': chaque nouvelle installation a 14 jours d\'essai.'),
        noscript=("Ce formulaire a besoin de JavaScript. Écrivez ESSAI sur WhatsApp au +223 97 12 62 02, ou utilisez le "
                  "formulaire Word ou PDF ci-dessus."),
        etapes=["Vous", "Votre activité", "Votre fonctionnement", "Accord et envoi"],
        etape_titres=["Vous et votre essai", "Votre activité", "Votre fonctionnement", "Conditions de l'essai et accord"],
        etape_aide=["Les champs marqués * sont obligatoires.",
                    "Cochez votre type de commerce : seules les questions de votre métier s'affichent.",
                    "Répondez à ce que vous savez. Une question sans réponse peut rester vide.",
                    "Lisez les conditions, cochez les trois cases et tapez votre nom pour signer."],
        req="obligatoire", precisez="Précisez", nombre="Nombre",
        types_titre="A. La boutique", types_q="Type de commerce (cochez un ou deux)",
        metier_titre="Questions selon votre métier", metier_aucun="Pas de question en plus pour votre type de commerce.",
        produits="B. Produits et stock", ventes="C. Ventes, clients et paiements", appareils="D. Appareils, Internet et électricité",
        appareils_q="Appareils que vous avez déjà (nombre)", personnel="E. Personnel et accès",
        besoins="F. Vos besoins et vos priorités", fonctions_q="Ce qui vous intéresse (cochez tout ce qui compte pour vous)",
        problemes_q="Vos 3 plus gros problèmes aujourd'hui dans la gestion de la boutique",
        formules="G. Formules et budget", f_formule="Formule", f_prix="Prix par mois", f_appareils="Appareils",
        f_contenu="Ce qu'elle comprend",
        conditions_titre="Conditions de l'essai", conditions_lien="Lire les conditions de l'essai sur une page à part",
        cgu="Conditions d'utilisation", donnees="Politique de confidentialité",
        signature="Nom et prénom de la personne qui accepte (vaut signature)",
        retour="Retour", suivant="Continuer", envoyer="Envoyer ma demande", envoi="Envoi…",
        brouillon="Vos réponses sont gardées sur cet appareil jusqu'à l'envoi.", effacer="Effacer mes réponses",
        effacer_ok="Effacer toutes vos réponses ?",
        fin_titre="Demande envoyée", fin_numero="Numéro de votre demande :",
        fin_texte=("Merci. Eden Dev vous contacte sur WhatsApp sous 1 jour ouvré pour préparer l'essai. Gardez ce numéro : "
                   "il sert à retrouver votre demande."),
        fin_imprimer="Imprimer ou enregistrer en PDF", fin_whatsapp="Écrire à Eden Dev sur WhatsApp",
        fin_wa_texte="Bonjour Eden Dev, j'ai envoyé la demande d'essai {numero} pour la boutique {boutique}.",
        recap="Récapitulatif de votre demande", accepte_le="Conditions acceptées le",
        erreurs=dict(
            champs="Remplissez les champs obligatoires (marqués *).",
            telephone="Numéro WhatsApp incomplet : tapez-le avec l'indicatif du pays, par exemple +223 70 00 00 00.",
            email="Adresse e-mail incomplète.", types="Cochez au moins un type de commerce.",
            accords="Cochez les trois cases et tapez votre nom pour accepter.",
            rapide="Envoi trop rapide : relisez vos réponses, puis envoyez de nouveau dans quelques secondes.",
            limite="Trop de demandes envoyées depuis cet appareil ou ce numéro : réessayez plus tard, ou écrivez-nous sur WhatsApp.",
            plein="Le formulaire reçoit trop de demandes en ce moment : écrivez-nous sur WhatsApp au +223 97 12 62 02.",
            longue="Réponses trop longues : raccourcissez les textes, puis envoyez de nouveau.",
            refusee="Demande refusée. Écrivez-nous sur WhatsApp au +223 97 12 62 02.",
            reseau="Pas d'Internet, ou serveur injoignable : vos réponses sont gardées, réessayez dans un moment.",
            autre="L'envoi n'a pas marché. Réessayez, ou écrivez-nous sur WhatsApp au +223 97 12 62 02."),
        cond_titre="Conditions de l'essai gratuit | GestiMarket",
        cond_description="Les conditions de l'essai gratuit de 14 jours de GestiMarket, le logiciel de caisse et de stock d'Eden Dev.",
        cond_h1="Conditions de l'essai gratuit",
        cond_version=f"Version {VERSION_CONDITIONS} · Éditeur : Eden Dev, Bamako (Mali) · WhatsApp {WHATSAPP} · {EMAIL}",
        cond_donnees_titre="Les réponses du formulaire",
        cond_voir=('Voir aussi les <a href="/conditions/">Conditions d\'utilisation</a> et la '
                   '<a href="/confidentialite/">Politique de confidentialité</a>. '
                   '<a href="/essai/">Demander un essai gratuit</a>.'),
    ),
    "en": dict(
        chemin="/en/trial/", chemin_conditions="/en/trial-terms/", chemin_cgu="/en/terms/", chemin_donnees="/en/privacy/",
        titre="GestiMarket free trial: request and questionnaire | Eden Dev",
        description=("Ask for a free 14-day trial of GestiMarket, Eden Dev's point-of-sale and stock software: a few "
                     "questions about your shop, and Eden Dev prepares the trial with you."),
        h1="Free 14-day trial",
        lead=("Answer a few questions about your shop: Eden Dev prepares the trial for your trade, then calls you to set it "
              "up with you. About 10 minutes."),
        points=["14 days free, no commitment", "PRO plan features, on 3 devices", "Your data stays on your devices",
                "Help from Eden Dev by WhatsApp, video call or a visit"],
        wa_texte=("Faster: write TRIAL on WhatsApp to +223 97 12 62 02. A robot asks you about 15 questions, with buttons to "
                  "tap: about 4 minutes. Write from your phone: on a computer, "
                  "WhatsApp does not always pass the message to the robot."),
        wa_bouton="Fill it in on WhatsApp", wa_mot="TRIAL",
        wa_affiche="Printable poster with the QR code",
        papier="Would you rather use paper?",
        papier_liens='Download the form as <a href="/essai/GestiMarket_demande_essai_questionnaire.docx">Word</a> or '
                     '<a href="/essai/GestiMarket_demande_essai_questionnaire.pdf">PDF</a> (in French), then send it back by '
                     'WhatsApp to <a href="https://wa.me/22397126202" rel="noopener">+223 97 12 62 02</a>.',
        seul=('You can also <a href="/en/download/">download GestiMarket</a> and start the trial on your own, right away: '
              'every new installation has a 14-day trial.'),
        noscript=("This form needs JavaScript. Write TRIAL on WhatsApp to +223 97 12 62 02, or use the Word or PDF form "
                  "above."),
        etapes=["You", "Your business", "How it works", "Agreement"],
        etape_titres=["You and your trial", "Your business", "How your shop works", "Trial terms and agreement"],
        etape_aide=["Fields marked * are required.",
                    "Tick your type of business: only the questions for your trade are shown.",
                    "Answer what you know. A question with no answer can stay empty.",
                    "Read the terms, tick the three boxes and type your name to sign."],
        req="required", precisez="Please specify", nombre="Number",
        types_titre="A. The shop", types_q="Type of business (tick one or two)",
        metier_titre="Questions for your trade", metier_aucun="No extra questions for your type of business.",
        produits="B. Products and stock", ventes="C. Sales, customers and payments", appareils="D. Devices, Internet and electricity",
        appareils_q="Devices you already have (number)", personnel="E. Staff and access",
        besoins="F. Your needs and priorities", fonctions_q="What interests you (tick everything that matters to you)",
        problemes_q="Your 3 biggest problems today in running the shop",
        formules="G. Plans and budget", f_formule="Plan", f_prix="Price per month", f_appareils="Devices",
        f_contenu="What it includes",
        conditions_titre="Trial terms", conditions_lien="Read the trial terms on a separate page",
        cgu="Terms of use", donnees="Privacy policy",
        signature="Full name of the person accepting (counts as a signature)",
        retour="Back", suivant="Continue", envoyer="Send my request", envoi="Sending…",
        brouillon="Your answers are kept on this device until you send them.", effacer="Clear my answers",
        effacer_ok="Clear all your answers?",
        fin_titre="Request sent", fin_numero="Your request number:",
        fin_texte=("Thank you. Eden Dev will contact you on WhatsApp within 1 working day to prepare the trial. Keep this "
                   "number: it is used to find your request."),
        fin_imprimer="Print or save as PDF", fin_whatsapp="Write to Eden Dev on WhatsApp",
        fin_wa_texte="Hello Eden Dev, I sent the trial request {numero} for the shop {boutique}.",
        recap="Summary of your request", accepte_le="Terms accepted on",
        erreurs=dict(
            champs="Fill in the required fields (marked *).",
            telephone="WhatsApp number incomplete: type it with the country code, for example +223 70 00 00 00.",
            email="E-mail address incomplete.", types="Tick at least one type of business.",
            accords="Tick the three boxes and type your name to accept.",
            rapide="Sent too fast: check your answers, then send again in a few seconds.",
            limite="Too many requests from this device or this number: try again later, or write to us on WhatsApp.",
            plein="The form is receiving too many requests right now: write to us on WhatsApp at +223 97 12 62 02.",
            longue="Answers too long: shorten the texts, then send again.",
            refusee="Request refused. Write to us on WhatsApp at +223 97 12 62 02.",
            reseau="No Internet, or server unreachable: your answers are kept, try again in a moment.",
            autre="Sending failed. Try again, or write to us on WhatsApp at +223 97 12 62 02."),
        cond_titre="Free trial terms | GestiMarket",
        cond_description="The terms of the free 14-day trial of GestiMarket, Eden Dev's point-of-sale and stock software.",
        cond_h1="Free trial terms",
        cond_version=f"Version {VERSION_CONDITIONS} · Publisher: Eden Dev, Bamako (Mali) · WhatsApp {WHATSAPP} · {EMAIL}",
        cond_donnees_titre="The answers in the form",
        cond_voir=('See also the <a href="/en/terms/">Terms of use</a> and the <a href="/en/privacy/">Privacy policy</a>. '
                   '<a href="/en/trial/">Ask for a free trial</a>.'),
    ),
}


# ───────────────────────────── HTML ─────────────────────────────
def e(s):
    return html.escape(s, quote=True)


def _modele(qq, l):
    m = qq["modele"]
    if isinstance(m, tuple):
        return m[0 if l == "fr" else 1]
    return m or ""


def champ(qq, l, t, legende=None):
    """Une question : data-id (clé), data-fr (libellé français gardé dans la fiche)."""
    lib = e(legende or qq[l])
    star = f' <span class="req" aria-hidden="true">*</span><span class="sr">({t["req"]})</span>' if qq["req"] else ""
    attrs = f'data-id="{qq["id"]}" data-fr="{e(qq["fr"])}"' + (" data-req" if qq["req"] else "")
    if qq["kind"] in ("texte", "long"):
        ph = _modele(qq, l)
        commun = (f'id="q-{qq["id"]}" name="{qq["id"]}"' + (f' placeholder="{e(ph)}"' if ph else "")
                  + (f' autocomplete="{qq["auto"]}"' if qq["auto"] else ' autocomplete="off"') + (" required" if qq["req"] else ""))
        if qq["kind"] == "long":
            entree = f'<textarea {commun} rows="3" maxlength="1500"></textarea>'
        else:
            entree = f'<input type="{qq["type"]}" {commun} maxlength="{120 if qq["type"] != "date" else 10}">'
        return (f'<div class="q" {attrs}><label for="q-{qq["id"]}">{lib}{star}</label>{entree}'
                f'<p class="err" hidden></p></div>')
    typ = "radio" if qq["kind"] == "un" else "checkbox"
    opts = []
    for i, op in enumerate(qq["options"]):
        opts.append(f'<label class="opt"><input type="{typ}" name="{qq["id"]}" value="{e(op["fr"])}"'
                    f'{" data-autre" if op["autre"] else ""}><span>{e(op[l])}</span></label>')
        if op["autre"]:
            opts.append(f'<input class="autre" type="text" name="{qq["id"]}__autre" maxlength="80" placeholder="{e(t["precisez"])}" '
                        f'aria-label="{e(qq[l])} : {e(t["precisez"])}" hidden>')
    return (f'<fieldset class="q" {attrs} data-kind="{qq["kind"]}"><legend>{lib}{star}</legend>'
            f'<div class="opts">{"".join(opts)}</div><p class="err" hidden></p></fieldset>')


def bloc(titre_fr, titre_l, contenu, extra="", tag="h3"):
    return f'<section class="bloc" data-fr="{e(titre_fr)}"{extra}><{tag}>{e(titre_l)}</{tag}>{contenu}</section>'


def page_essai(l):
    """Corps de la page /essai/ (l = "fr") ou /en/trial/ (l = "en")."""
    t = T[l]
    i = 1 if l == "en" else 0
    # Étape 1
    e1 = "".join(bloc(fr, en if l == "en" else fr, "".join(champ(qq, l, t) for qq in qs)) for _, fr, en, qs in PARTIE1)
    # Étape 2 : types, questions de la boutique, métiers
    familles = []
    for fam_fr, fam_en, options in TYPES:
        cases = []
        for op in options:
            bl = f' data-bloc="{op["bloc"]}"' if op["bloc"] else ""
            au = " data-autre" if op["autre"] else ""
            cases.append(f'<label class="opt"><input type="checkbox" name="types" value="{e(op["fr"])}"{bl}{au}>'
                         f'<span>{e(op[l])}</span></label>')
            if op["autre"]:
                cases.append(f'<input class="autre" type="text" name="types__autre" maxlength="80" placeholder="{e(t["precisez"])}" '
                             f'aria-label="{e(t["precisez"])}" hidden>')
        familles.append(f'<div class="famille"><p class="fam">{e(fam_en if l == "en" else fam_fr)}</p>'
                        f'<div class="opts">{"".join(cases)}</div></div>')
    types = (f'<fieldset class="q types" data-id="types" data-fr="Type de commerce" data-req data-kind="plusieurs">'
             f'<legend>{e(t["types_q"])} <span class="req" aria-hidden="true">*</span><span class="sr">({t["req"]})</span></legend>'
             f'{"".join(familles)}<p class="err" hidden></p></fieldset>')
    a = bloc("A. La boutique", t["types_titre"], types + "".join(champ(qq, l, t) for qq in BOUTIQUE))
    metiers = "".join(
        f'<section class="bloc metier" data-bloc="{b}" data-fr="{e(tfr)}" hidden><h4>{e(ten if l == "en" else tfr)}</h4>'
        f'{"".join(champ(qq, l, t) for qq in qs)}</section>' for b, tfr, ten, qs in METIERS)
    metier = (f'<section class="metiers"><h3>{e(t["metier_titre"])}</h3><p class="metier-aucun muted">{e(t["metier_aucun"])}</p>'
              f'{metiers}</section>')
    e2 = a + metier
    # Étape 3
    appareils = "".join(
        f'<div class="q app" data-id="{aid}" data-fr="{e(afr)}"><label for="q-{aid}">{e(aen if l == "en" else afr)}</label>'
        f'<input type="number" id="q-{aid}" name="{aid}" min="0" max="99" inputmode="numeric" placeholder="0"></div>'
        for aid, afr, aen in APPAREILS)
    d = (f'<p class="muted">{e(APPAREILS_INTRO[i])}</p><p class="sous">{e(t["appareils_q"])}</p>'
         f'<div class="apps">{appareils}</div>' + "".join(champ(qq, l, t) for qq in RESEAU))
    fonctions = champ(q("fonctions", "Ce qui vous intéresse", "What interests you", "plusieurs", FONCTIONS), l, t,
                      legende=t["fonctions_q"])
    f = (fonctions + f'<p class="sous">{e(t["problemes_q"])}</p>' + "".join(champ(qq, l, t) for qq in BESOINS))
    lignes = "".join(f'<tr><th scope="row">{n}</th><td>{p}</td><td>{ap}</td><td>{e(cen if l == "en" else cfr)}</td></tr>'
                     for n, p, ap, cfr, cen in FORMULES)
    g = (f'<p class="muted">{e(FORMULES_INTRO[i])}</p><div class="tablewrap"><table class="t"><thead><tr>'
         f'<th>{t["f_formule"]}</th><th>{t["f_prix"]}</th><th>{t["f_appareils"]}</th><th>{t["f_contenu"]}</th></tr></thead>'
         f'<tbody>{lignes}</tbody></table></div>' + "".join(champ(qq, l, t) for qq in BUDGET))
    e3 = (bloc("B. Produits et stock", t["produits"], "".join(champ(qq, l, t) for qq in PRODUITS))
          + bloc("C. Ventes, clients et paiements", t["ventes"], "".join(champ(qq, l, t) for qq in VENTES))
          + bloc("D. Appareils, Internet et électricité", t["appareils"], d)
          + bloc("E. Personnel et accès", t["personnel"], "".join(champ(qq, l, t) for qq in PERSONNEL))
          + bloc("F. Vos besoins et vos priorités", t["besoins"], f)
          + bloc("G. Formules et budget", t["formules"], g))
    # Étape 4
    conditions = "".join(f"<li>{e(c[i])}</li>" for c in CONDITIONS)
    accords = "".join(
        f'<label class="accord"><input type="checkbox" name="accord_{aid}" value="oui" required><span>{e(en if l == "en" else fr)}'
        + (f' (<a href="{t["chemin_conditions"]}" target="_blank" rel="noopener">{e(t["conditions_titre"])}</a>)' if aid == "essai" else "")
        + (f' (<a href="{t["chemin_cgu"]}" target="_blank" rel="noopener">{e(t["cgu"])}</a>, '
           f'<a href="{t["chemin_donnees"]}" target="_blank" rel="noopener">{e(t["donnees"])}</a>)' if aid == "conditions" else "")
        + '</span></label>' for aid, fr, en in ACCORDS)
    e4 = (f'<section class="bloc"><h3>{e(t["conditions_titre"])}</h3><ol class="conditions">{conditions}</ol>'
          f'<p class="muted">{e(DONNEES_DEMANDE[i])}</p>'
          f'<p><a href="{t["chemin_conditions"]}" target="_blank" rel="noopener">{e(t["conditions_lien"])}</a></p>'
          f'<div class="accords">{accords}<p class="err" hidden></p></div>'
          f'<div class="q" data-id="signature" data-fr="Signature" data-req><label for="q-signature">{e(t["signature"])} '
          f'<span class="req" aria-hidden="true">*</span></label>'
          f'<input type="text" id="q-signature" name="signature" maxlength="80" autocomplete="name" required><p class="err" hidden></p></div></section>')

    etapes = [e1, e2, e3, e4]
    sections = "".join(
        f'<section class="etape" data-etape="{n + 1}"{" hidden" if n else ""} aria-labelledby="etape-{n + 1}">'
        f'<h2 id="etape-{n + 1}" tabindex="-1">{n + 1}. {e(t["etape_titres"][n])}</h2>'
        f'<p class="aide">{e(t["etape_aide"][n])}</p>{c}</section>' for n, c in enumerate(etapes))
    progression = "".join(f'<li data-etape="{n + 1}"{' aria-current="step"' if n == 0 else ""}><span>{n + 1}</span>{e(nom)}</li>'
                          for n, nom in enumerate(t["etapes"]))
    messages = e(json.dumps(t["erreurs"] | {"envoi": t["envoi"], "envoyer": t["envoyer"],
                                                            "effacer_ok": t["effacer_ok"], "wa": t["fin_wa_texte"],
                                                            "accepte_le": t["accepte_le"]}, ensure_ascii=False))
    points = "".join(f"<li>{e(p)}</li>" for p in t["points"])
    return f"""<section class="page-head essai-tete"><div class="wrap">
  <h1>{e(t["h1"])}</h1>
  <p class="lead">{e(t["lead"])}</p>
  <ul class="checks essai-points">{points}</ul>
  <div class="essai-wa">
    <p>{e(t["wa_texte"])} <a href="/essai/GestiMarket_affiche_essai_WhatsApp.pdf">{e(t["wa_affiche"])}</a></p>
    <a class="btn btn-green" href="https://wa.me/22397126202?text={t["wa_mot"]}" rel="noopener">{e(t["wa_bouton"])}</a>
  </div>
  <p class="papier"><strong>{e(t["papier"])}</strong> {t["papier_liens"]}</p>
  <p class="papier">{t["seul"]}</p>
</div></section>
<div class="wrap essai">
  <noscript><p class="msg msg-warn">{e(t["noscript"])}</p></noscript>
  <ol class="progression" aria-label="{e(t["etapes"][0])} → {e(t["etapes"][-1])}">{progression}</ol>
  <form id="essai" class="essai-form" novalidate data-langue="{l}" data-messages="{messages}" hidden>
    <div class="hp" aria-hidden="true"><label>Laisser vide<input type="text" name="gm_site_web" tabindex="-1" autocomplete="off"></label></div>
    {sections}
    <div class="msg msg-warn global" role="alert" hidden></div>
    <div class="nav-etapes">
      <button type="button" class="btn btn-light" data-action="retour" hidden>{e(t["retour"])}</button>
      <button type="button" class="btn btn-green" data-action="suivant">{e(t["suivant"])}</button>
      <button type="submit" class="btn btn-primary" data-action="envoyer" hidden>{e(t["envoyer"])}</button>
    </div>
    <p class="brouillon muted">{e(t["brouillon"])} <button type="button" class="lien" data-action="effacer">{e(t["effacer"])}</button></p>
  </form>
  <section id="essai-fin" class="essai-fin" hidden>
    <div class="msg msg-ok">
      <h2>{e(t["fin_titre"])}</h2>
      <p>{e(t["fin_numero"])} <strong class="numero"></strong></p>
      <p>{e(t["fin_texte"])}</p>
      <div class="btns">
        <button type="button" class="btn btn-green" data-action="imprimer">{e(t["fin_imprimer"])}</button>
        <a class="btn btn-light wa" href="https://wa.me/22397126202" rel="noopener">{e(t["fin_whatsapp"])}</a>
      </div>
    </div>
    <h2 class="recap-titre">{e(t["recap"])}</h2>
    <div class="recap"></div>
  </section>
</div>"""


def page_conditions(l):
    t = T[l]
    i = 1 if l == "en" else 0
    points = "".join(f"<li>{e(c[i])}</li>" for c in CONDITIONS)
    return f"""<section class="page-head"><div class="wrap">
  <h1>{e(t["cond_h1"])}</h1>
  <p>{e(t["cond_version"])}</p>
</div></section>
<section class="block"><div class="wrap prose">
  <ol class="conditions">{points}</ol>
  <h2>{e(t["cond_donnees_titre"])}</h2>
  <p>{e(DONNEES_DEMANDE[i])}</p>
  <p>{t["cond_voir"]}</p>
</div></section>"""
