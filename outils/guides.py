"""Guides pratiques du site gestimarket.shop (rubrique /guides/), lus par generer_site.py.

Règle du site : les conseils généraux valent pour toutes les boutiques ; la partie « Avec GestiMarket » ne décrit
que ce que l'application fait vraiment (vérifié dans le manuel docs/manuel/fr et le code de l'app).
Le corps est du HTML simple : h2, p, ul.checks, ol, table.t.
"""

PUBLIE = "2026-12-16"


def ul(*items):
    return '<ul class="checks">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"


def ol(*items):
    return "<ol>" + "".join(f"<li>{x}</li>" for x in items) + "</ol>"


GUIDES = [
    # ─────────────────────────────────────────────────────────────────────────────
    dict(
        slug="gerer-stock-boutique",
        icone="box",
        titre="Comment gérer le stock d'une boutique, sans cahier · Guide GestiMarket",
        h1="Comment gérer le stock d'une boutique",
        court="Fiches produits, entrées et sorties, seuil d'alerte, dates de péremption et comptage : la méthode simple.",
        description="Gérer le stock d'une boutique ou d'une supérette : une fiche par produit, chaque entrée et sortie "
                    "notée, un seuil d'alerte bien calculé, les dates de péremption et un comptage régulier. Exemples en FCFA.",
        chapo="Savoir ce qui reste, ce qui manque et ce qui se perd : quatre habitudes suffisent, qu'on tienne un cahier ou un logiciel.",
        image="telephone-stock.jpg",
        partage="partage-accueil.jpg",
        bref=["Une fiche par produit : prix d'achat, prix de vente, stock, seuil d'alerte.",
              "Chaque entrée (livraison) et chaque sortie (vente, perte, casse) est notée.",
              "Un seuil d'alerte par produit dit quand recommander.",
              "Un comptage régulier corrige les écarts et montre d'où ils viennent."],
        corps=f"""
<h2>Pourquoi le stock « disparaît »</h2>
<p>Dans une boutique, l'écart entre ce qu'on croit avoir et ce qu'on a vraiment vient presque toujours des mêmes causes : des ventes oubliées dans le cahier, des produits cassés ou périmés jetés sans être notés, des erreurs à la réception d'une livraison, et parfois du vol. Le but n'est pas d'avoir zéro écart, mais de savoir d'où il vient pour le réduire.</p>

<h2>1. Une fiche pour chaque produit</h2>
<p>Chaque article vendu a sa fiche : nom, catégorie, prix d'achat, prix de vente, stock de départ et seuil d'alerte. Pour un produit vendu au carton et à l'unité, notez les deux formats (un carton de 24 = 24 unités) : le stock reste juste quelle que soit la façon de vendre.</p>

<h2>2. Noter chaque entrée et chaque sortie</h2>
{ul("<strong>Livraison du fournisseur</strong> : une entrée, avec la quantité reçue et le prix payé. Comptez la livraison avant de signer le bon.",
    "<strong>Vente</strong> : une sortie, au moment de la vente, pas le soir de mémoire.",
    "<strong>Perte, casse, produit périmé, vol</strong> : une sortie avec son motif.",
    "<strong>Retour d'un client</strong> : une entrée si l'article peut être revendu.")}

<h2>3. Fixer un seuil d'alerte</h2>
<p>Le seuil d'alerte est la quantité en dessous de laquelle il faut recommander. Une règle simple : <strong>ventes moyennes par jour × jours de livraison + une petite réserve</strong>.</p>
<p>Exemple : vous vendez 6 paquets de sucre par jour et le grossiste livre en 3 jours. 6 × 3 = 18, plus une réserve de 6 : le seuil est de <strong>24 paquets</strong>. Sous 24, vous commandez.</p>

<h2>4. Surveiller les dates de péremption</h2>
<p>Rangez devant les produits qui périment le plus tôt : <strong>premier périmé, premier sorti</strong>. Chaque semaine, regardez les produits qui périment dans le mois pour les mettre en avant ou en promotion avant qu'il ne soit trop tard.</p>

<h2>5. Compter régulièrement</h2>
<p>Comptez chaque mois les produits qui comptent le plus (ceux qui se vendent le plus, ceux qui coûtent cher, ceux qui disparaissent souvent) et, une fois par an, tout le magasin. Le guide <a href="/guides/faire-inventaire-superette/">Faire l'inventaire d'une supérette</a> donne la marche à suivre.</p>

<h2>Avec GestiMarket</h2>
{ul("Chaque vente en caisse décompte le stock, au carton ou à l'unité.",
    "Une réception de fournisseur augmente le stock et recalcule le prix d'achat moyen.",
    "<strong>Ajuster</strong> : inventaire, ou perte, casse, péremption, vol. Chaque mouvement est noté avec son auteur.",
    "La page <strong>Stock &amp; inventaire</strong> montre les produits en rupture, ceux sous leur seuil, ceux qui périment bientôt, et la valeur du stock au prix d'achat et au prix de vente.",
    "Couleurs et tailles : chaque combinaison (par exemple Rouge, M) a son propre stock.",
    "Un catalogue existant s'importe depuis Excel (fichier CSV).",
    "Tout marche sur un téléphone Android ou un PC, même sans Internet.")}
""",
        faq=[("Comment calculer le seuil d'alerte d'un produit ?",
              "Multipliez les ventes moyennes par jour par le nombre de jours que met la livraison, puis ajoutez une petite réserve. "
              "Exemple : 6 paquets par jour × 3 jours = 18, plus 6 de réserve : seuil de 24 paquets."),
             ("Faut-il un ordinateur pour gérer son stock ?",
              "Non. GestiMarket marche sur un téléphone ou une tablette Android, même sans Internet. Un PC Windows peut être ajouté plus tard."),
             ("À quelle fréquence faut-il compter le stock ?",
              "Les produits importants chaque mois, tout le magasin au moins une fois par an, et dès qu'un écart paraît anormal.")],
        lies=["faire-inventaire-superette", "vente-a-credit-dettes-clients", "choisir-logiciel-caisse-mali"],
    ),
    # ─────────────────────────────────────────────────────────────────────────────
    dict(
        slug="vente-a-credit-dettes-clients",
        icone="users",
        titre="Vente à crédit : suivre les dettes des clients sans cahier · Guide GestiMarket",
        h1="Vente à crédit : suivre les dettes des clients sans cahier",
        court="Plafond par client, versements, avances et relevé : encadrer le crédit pour ne plus perdre d'argent.",
        description="Vendre à crédit sans perdre d'argent : un plafond par client, chaque achat et versement noté, les avances "
                    "des clients, un relevé clair et le total des dettes suivi chaque semaine.",
        chapo="Le crédit fidélise les bons clients du quartier, mais un cahier mal tenu fait perdre de l'argent. Voici comment l'encadrer.",
        image="telephone-tableau.jpg",
        partage="partage-accueil.jpg",
        bref=["Un plafond de crédit par client, décidé à l'avance.",
              "Chaque achat à crédit et chaque versement noté, avec la date.",
              "Un relevé clair à montrer au client.",
              "Le total des dettes de la boutique suivi chaque semaine."],
        corps=f"""
<h2>Les risques du cahier de crédit</h2>
<p>Pages perdues ou mouillées, écritures illisibles, montants contestés (« je t'ai déjà payé la semaine dernière »), dettes oubliées quand le vendeur change… Et surtout, personne ne voit le total que les clients doivent à la boutique. C'est pourtant de l'argent qui manque pour racheter la marchandise.</p>

<h2>1. Décider un plafond pour chaque client</h2>
<p>Avant de vendre à crédit, fixez le montant maximum qu'un client peut devoir. Commencez petit, par exemple une semaine de ses achats habituels, et augmentez pour les clients qui remboursent à temps. Pas de plafond, pas de crédit.</p>

<h2>2. Noter chaque opération</h2>
<p>Chaque achat mis en dette (date, articles, montant), chaque versement et chaque retour d'article. Le solde doit se calculer tout seul à partir de ces opérations, jamais être réécrit à la main.</p>

<h2>3. Accepter aussi les avances</h2>
<p>Certains clients préfèrent déposer de l'argent à l'avance, par exemple en début de mois. C'est l'inverse d'une dette : des fonds que la boutique garde pour le client et qu'elle déduit de ses prochains achats.</p>

<h2>4. Montrer un relevé</h2>
<p>Un relevé qui liste chaque achat et chaque versement évite les disputes : le client voit d'où vient le montant qu'on lui demande.</p>

<h2>5. Suivre le total des dettes</h2>
<p>Chaque semaine, regardez la somme que les clients doivent à la boutique et les plus gros soldes. Relancez avant que la dette ne dépasse ce que le client peut payer.</p>

<h2>Avec GestiMarket</h2>
{ul("Chaque client a <strong>un seul solde</strong> : en rouge, il doit de l'argent (dette) ; en vert, il a déposé des fonds.",
    "En caisse, « <strong>Compte client</strong> » : les fonds servent d'abord, puis le reste devient une dette, dans la limite du <strong>plafond de crédit</strong> du client (0 = pas de crédit).",
    "<strong>Versement</strong> : l'argent rembourse d'abord la dette, le reste devient des fonds.",
    "Rendre des fonds à un client demande le code PIN d'un gestionnaire.",
    "Le <strong>relevé de compte</strong> montre les achats, les versements, les fonds rendus et les retours.",
    "Le total des créances s'affiche sur la page Clients et sur le tableau de bord ; un filtre montre les clients « avec une dette ».",
    "Avec les formules PRO et BUSINESS, le <strong>client fidèle</strong> gagne des étoiles et un bonus sur ses achats.")}
""",
        faq=[("Comment fixer le plafond de crédit d'un client ?",
              "Commencez petit, par exemple l'équivalent d'une semaine de ses achats habituels, puis augmentez-le s'il rembourse à temps."),
             ("Que se passe-t-il si un client verse plus que sa dette ?",
              "Dans GestiMarket, le versement rembourse d'abord la dette ; le reste devient des fonds sur le compte du client, utilisés pour ses prochains achats."),
             ("Peut-on vendre à crédit sans Internet ?",
              "Oui. Les comptes clients, le crédit et les versements marchent sans Internet, comme le reste de la caisse.")],
        lies=["gerer-stock-boutique", "orange-money-wave-caisse", "choisir-logiciel-caisse-mali"],
    ),
    # ─────────────────────────────────────────────────────────────────────────────
    dict(
        slug="faire-inventaire-superette",
        icone="search",
        titre="Faire l'inventaire d'une supérette ou d'une boutique, pas à pas · Guide GestiMarket",
        h1="Faire l'inventaire d'une supérette, pas à pas",
        court="Préparer, compter zone par zone, saisir les écarts et en tirer des leçons.",
        description="Inventaire d'une supérette ou d'une boutique : quand le faire, comment le préparer, compter zone par zone, "
                    "saisir les quantités comptées, expliquer les écarts et calculer la valeur du stock.",
        chapo="Un inventaire bien préparé dit exactement ce que vaut votre stock et où partent les pertes.",
        image="telephone-stock.jpg",
        partage="partage-accueil.jpg",
        bref=["Préparer : ranger, regrouper les produits identiques, choisir un moment calme.",
              "Compter zone par zone, réserve comprise, à deux.",
              "Saisir les quantités comptées et noter le motif de chaque écart.",
              "Analyser : valeur du stock, produits en écart, causes."],
        corps=f"""
<h2>Quand faire l'inventaire</h2>
<p>Au moins une fois par an pour tout le magasin, souvent en fin d'année. Entre-temps, des comptages plus courts chaque mois sur les produits qui comptent le plus : ceux qui se vendent beaucoup, ceux qui coûtent cher et ceux qui disparaissent souvent. Choisissez un moment calme : avant l'ouverture, après la fermeture ou un jour de faible affluence.</p>

<h2>1. Préparer</h2>
{ul("Rangez les rayons et la réserve, et regroupez les produits identiques.",
    "Enregistrez toutes les livraisons reçues et toutes les ventes avant de commencer.",
    "Mettez de côté les produits abîmés ou périmés et comptez-les à part.",
    "Découpez le magasin en zones (rayon, frigo, réserve) et donnez une zone à chaque équipe de deux.")}

<h2>2. Compter</h2>
{ul("Une personne compte, l'autre note. Pour les produits chers, recomptez.",
    "Comptez séparément les cartons fermés et les unités au détail.",
    "Ne déplacez pas de produits d'une zone à l'autre pendant le comptage.",
    "Idéalement, la boutique est fermée. Sinon, comptez un rayon et saisissez-le tout de suite, avant qu'il ne se vende.")}

<h2>3. Saisir et corriger</h2>
<p>Pour chaque produit, saisissez la quantité comptée : l'écart avec le stock prévu apparaît. Notez la cause quand vous la connaissez : casse, produit périmé, vol, erreur de réception ou vente non enregistrée.</p>

<h2>4. Analyser</h2>
{ul("<strong>Valeur du stock</strong> au prix d'achat (ce que vous avez payé) et au prix de vente (ce que vous pouvez encaisser).",
    "<strong>Produits en écart</strong> : mieux les ranger, mieux contrôler les réceptions, ou les placer plus près de la caisse.",
    "<strong>Produits qui ne bougent pas</strong> : une promotion, puis ne plus en commander autant.")}

<h2>Avec GestiMarket</h2>
{ul("<strong>Stock &amp; inventaire → Ajuster</strong> : choisissez « Inventaire / correction », puis saisissez la quantité comptée, ou ajoutez et retirez des unités.",
    "Les pertes, la casse, les produits périmés et le vol ont leur propre motif.",
    "Chaque mouvement est noté avec son auteur, sa date et une note (par exemple « inventaire mensuel »).",
    "Pour un produit à couleurs ou tailles, chaque combinaison est comptée à part ; le stock du produit suit.",
    "La valeur du stock s'affiche au prix d'achat et au prix de vente, avec l'historique des mouvements.",
    "Avec le <a href=\"/plan-3d/\">plan du magasin</a>, chaque produit a son meuble, son étage et sa case : chaque équipe sait ce qu'elle doit trouver dans sa zone.",
    "Avec les formules PRO et BUSINESS, plusieurs gestionnaires saisissent en même temps, chacun sur son appareil relié au serveur de la boutique.")}
""",
        faq=[("Combien de temps dure l'inventaire d'une supérette ?",
              "Cela dépend du nombre de produits et de personnes. Le plus long est souvent la préparation : un magasin rangé, avec les produits identiques regroupés, se compte beaucoup plus vite."),
             ("Faut-il fermer la boutique pendant l'inventaire ?",
              "C'est l'idéal. Sinon, comptez zone par zone et saisissez chaque zone tout de suite, avant que de nouvelles ventes ne changent le stock."),
             ("Que faire des écarts trouvés ?",
              "Corrigez le stock avec la quantité comptée, notez la cause quand vous la connaissez, puis regardez quels produits reviennent souvent : ce sont eux qu'il faut mieux surveiller.")],
        lies=["gerer-stock-boutique", "organiser-rayons-plan-magasin", "caisse-sans-internet"],
    ),
    # ─────────────────────────────────────────────────────────────────────────────
    dict(
        slug="orange-money-wave-caisse",
        icone="card",
        titre="Encaisser Orange Money, Wave, Moov et PI-SPI à la caisse · Guide GestiMarket",
        h1="Encaisser Orange Money, Wave, Moov et PI-SPI à la caisse",
        court="QR marchand, vérification du paiement, référence de la transaction et contrôle du soir.",
        description="Accepter Orange Money, Wave, Moov Money et PI-SPI (BCEAO) en boutique sans erreur : compte marchand, "
                    "QR code, vérification du paiement, référence de la transaction, paiement en plusieurs moyens, contrôle du soir.",
        chapo="Les clients paient de plus en plus avec leur téléphone. Bien organisé, le paiement mobile est aussi rapide que les espèces et ne laisse pas d'écart dans la caisse.",
        image="ecran-client.jpg",
        partage="partage-accueil.jpg",
        bref=["Afficher le QR marchand de chaque opérateur au comptoir ou sur l'écran client.",
              "Vérifier l'arrivée de l'argent sur le téléphone de la boutique avant de valider.",
              "Noter la référence de la transaction avec la vente.",
              "Le soir, comparer chaque opérateur avec ce qui est arrivé sur le compte."],
        corps=f"""
<h2>Un compte marchand plutôt qu'un numéro personnel</h2>
<p>Un compte marchand (code marchand) sépare l'argent de la boutique de l'argent personnel, et son QR code évite les erreurs de numéro. Renseignez-vous auprès de chaque opérateur sur ses conditions et ses frais : ils changent selon le pays et l'opérateur.</p>

<h2>Les étapes d'un paiement mobile sans erreur</h2>
{ol("Annoncez le montant au client.",
    "Le client scanne le QR code, ou tape le code ou le numéro marchand.",
    "Vérifiez sur le téléphone de la boutique (SMS ou application de l'opérateur) que l'argent est bien arrivé.",
    "Notez la référence de la transaction.",
    "Validez la vente et donnez le ticket.")}
<p class="note-box">Ne validez jamais une vente sur la foi d'un écran montré par le client : une capture d'écran peut être fausse ou ancienne. Seule l'arrivée de l'argent sur le compte de la boutique compte.</p>

<h2>PI-SPI : un seul QR pour toutes les banques et tous les portefeuilles de l'UEMOA</h2>
<p>PI-SPI est le système de paiement instantané de la BCEAO. Le client paie depuis l'application de sa banque ou de son portefeuille électronique, en francs CFA (XOF), dans les pays de l'UEMOA. Quand le QR contient le montant, le client n'a rien à taper : il scanne et confirme.</p>

<h2>Le contrôle du soir</h2>
<p>À la fermeture, comparez les espèces comptées aux ventes en espèces, puis, pour chaque opérateur, les ventes enregistrées à l'argent arrivé sur le compte marchand. Un écart se retrouve vite grâce aux références notées.</p>

<h2>Avec GestiMarket</h2>
{ul("<strong>Paramètres → Paiements</strong> : Orange Money, et les autres opérateurs à ajouter (Wave, Moov Money, MTN MoMo, Airtel Money, Free Money, Mixx by Yas, T-Money, Flooz, Celtiis Cash, Telecel Money, M-Pesa…), avec votre numéro marchand et votre QR.",
    "Le <strong>QR marchand s'affiche sur l'écran client</strong> : le client scanne et paie, la caissière saisit la référence reçue par SMS. La référence peut être rendue obligatoire.",
    "<strong>PI-SPI</strong> : GestiMarket affiche un QR avec le <strong>montant exact et la référence de la vente</strong>, aussi sur l'écran client. Un QR fixe du comptoir peut aussi être imprimé.",
    "<strong>Paiement partiel</strong> : une même vente peut combiner plusieurs moyens, par exemple espèces + Orange Money.",
    "GestiMarket ne touche pas à l'argent : le client paie directement sur le compte de la boutique.")}
<p>Pour la mise en place, voir aussi <a href="/pays-et-paiements/">Pays et paiements</a>.</p>
""",
        faq=[("Le client montre une capture d'écran du paiement : est-ce suffisant ?",
              "Non. Vérifiez toujours l'arrivée de l'argent sur le téléphone ou le compte de la boutique avant de valider la vente : une capture peut être fausse ou ancienne."),
             ("Peut-on payer une partie en espèces et le reste par Orange Money ?",
              "Oui. Dans GestiMarket, « Paiement partiel » combine plusieurs moyens de paiement pour une même vente."),
             ("GestiMarket prend-il une commission sur les paiements mobiles ?",
              "Non. L'argent va directement de l'opérateur au compte marchand de la boutique ; GestiMarket affiche le QR et enregistre la vente. Seuls les frais éventuels de l'opérateur s'appliquent.")],
        lies=["vente-a-credit-dettes-clients", "caisse-sans-internet", "choisir-logiciel-caisse-mali"],
    ),
    # ─────────────────────────────────────────────────────────────────────────────
    dict(
        slug="caisse-sans-internet",
        icone="wifi",
        titre="Une caisse qui marche sans Internet : comment ça marche · Guide GestiMarket",
        h1="Une caisse qui marche sans Internet : comment ça marche",
        court="Logiciel en ligne ou local, plusieurs caisses sur le Wi-Fi sans forfait, sauvegardes : ce qu'il faut savoir.",
        description="Logiciel de caisse sans Internet : la différence entre logiciel en ligne et logiciel local, plusieurs caisses "
                    "sur le Wi-Fi de la boutique sans forfait, ce qui demande Internet, les questions à poser et les sauvegardes.",
        chapo="Réseau coupé, forfait épuisé, connexion lente : la caisse ne doit jamais s'arrêter. Voici ce qu'il faut savoir avant de choisir.",
        image="telephone-reseau.jpg",
        partage="partage-fonctionnement.jpg",
        bref=["Les données doivent être enregistrées dans la boutique, pas seulement sur Internet.",
              "Plusieurs caisses peuvent travailler ensemble sur le Wi-Fi local, sans forfait.",
              "Internet ne sert qu'à quelques tâches : mises à jour, suivi à distance, abonnement.",
              "Une sauvegarde automatique chaque jour, avec une copie hors de la boutique."],
        corps=f"""
<h2>Logiciel en ligne ou logiciel local : la différence</h2>
<p>Un logiciel <strong>en ligne</strong> garde les données sur un serveur, sur Internet. Sans connexion, la caisse s'arrête, ou passe dans un mode réduit qui devra tout envoyer plus tard. Un logiciel <strong>local</strong> garde les données dans la boutique : il marche de la même façon avec ou sans Internet.</p>

<h2>Plusieurs caisses sans Internet : le réseau local</h2>
<p>Un Wi-Fi n'a pas besoin d'Internet. Un routeur Wi-Fi, ou le partage de connexion d'un téléphone, même sans forfait, crée un réseau local dans la boutique. Les caisses, les téléphones et l'écran client se relient par ce réseau à l'appareil qui garde les données.</p>

<h2>Les questions à poser avant de choisir</h2>
{ul("Que se passe-t-il si Internet coupe au milieu d'une vente ?",
    "Où sont enregistrées mes ventes : dans la boutique ou chez le vendeur du logiciel ?",
    "Combien de caisses peuvent travailler ensemble sans Internet ?",
    "Que faut-il faire quand le réseau revient ? Y a-t-il un risque de ventes en double ?",
    "Comment sont faites les sauvegardes, et où ?")}

<h2>Avec GestiMarket</h2>
{ul("Un appareil est le <strong>serveur de la boutique</strong> : un PC, une tablette ou un téléphone Android. Il garde les données.",
    "Les ventes, le stock, les clients, le plan et les rapports marchent <strong>sans Internet</strong>.",
    "Les autres appareils se relient au serveur par le Wi-Fi ou le partage de connexion d'un téléphone (3 postes avec PRO, 10 avec BUSINESS).",
    "Il n'y a rien à « synchroniser » : tous les appareils travaillent en direct sur la même base. Une vente déjà enregistrée n'est jamais comptée deux fois.",
    "Si un appareil perd le Wi-Fi, il affiche « Serveur injoignable » et reprend dès que le Wi-Fi revient.",
    "La licence est vérifiée sur l'appareil, sans Internet.",
    "Une <strong>sauvegarde automatique</strong> est faite chaque jour, au besoin protégée par un mot de passe.",
    "Internet sert seulement à créer le compte, payer l'abonnement, suivre la boutique de loin, recevoir les mises à jour et envoyer une copie de sauvegarde vers Google Drive ou WhatsApp.")}
<p>Tous les détails : <a href="/fonctionnement/">Comment fonctionne GestiMarket</a>.</p>
""",
        faq=[("Faut-il un ordinateur comme serveur ?",
              "Non. Avec GestiMarket, un téléphone ou une tablette Android peut être le serveur de la boutique et relier d'autres caisses et une TV comme écran client."),
             ("Que se passe-t-il si le serveur s'éteint ?",
              "Les autres appareils affichent « Serveur injoignable » et reprennent dès qu'il est rallumé. Gardez le serveur branché pendant les heures d'ouverture."),
             ("Le partage de connexion d'un téléphone consomme-t-il du forfait ?",
              "Pas pour le travail entre les caisses : les appareils se parlent sur le réseau local. Seules les tâches qui demandent Internet (mises à jour, suivi à distance) utilisent le forfait.")],
        lies=["orange-money-wave-caisse", "choisir-logiciel-caisse-mali", "faire-inventaire-superette"],
    ),
    # ─────────────────────────────────────────────────────────────────────────────
    dict(
        slug="organiser-rayons-plan-magasin",
        icone="map",
        titre="Bien organiser les rayons d'une boutique avec le plan du magasin · Guide GestiMarket",
        h1="Bien organiser les rayons d'une boutique, avec le plan du magasin",
        court="Hauteur des yeux, familles, allées, caisse : les règles simples, puis le plan 2D/3D pour les appliquer.",
        description="Organiser les rayons d'une boutique ou d'une supérette : les produits à hauteur des yeux, les familles, "
                    "la largeur des allées, la zone de caisse, puis un plan 2D et 3D pour ranger et retrouver chaque produit.",
        chapo="Un client qui trouve vite achète plus, et un employé qui sait où ranger perd moins de temps. Quelques règles simples, puis le plan pour les appliquer.",
        image="plan-3d-magasin.jpg",
        partage="partage-plan-3d.jpg",
        bref=["À hauteur des yeux : les produits qui rapportent le plus.",
              "Les produits d'une même famille ensemble, ceux achetés ensemble côte à côte.",
              "Des allées d'au moins 0,90 m, 1,20 m pour un chariot.",
              "Chaque produit a une place fixe, connue de toute l'équipe."],
        corps=f"""
<h2>Les règles de base</h2>
{ul("<strong>À hauteur des yeux</strong> : les produits qui rapportent le plus. <strong>En bas</strong> : les produits lourds et volumineux (sacs de riz, packs d'eau). <strong>En haut</strong> : les produits légers et le petit stock.",
    "<strong>Par famille</strong> : épicerie, boissons, hygiène, entretien… et, dans une famille, les produits achetés ensemble côte à côte.",
    "<strong>Les produits de tous les jours au fond</strong> ou à l'opposé de l'entrée : le client traverse la boutique et voit le reste.",
    "<strong>Près de la caisse</strong> : les petits achats d'impulsion.",
    "<strong>Les allées</strong> : au moins 0,90 m pour passer avec un panier, 1,20 m pour un chariot.",
    "<strong>Le frais et le froid</strong> : près des prises, à l'abri du soleil, et vérifiés en premier pour les dates.")}

<h2>Pourquoi dessiner le plan</h2>
<p>Le plan sert à décider avant de déplacer les meubles, à former un nouvel employé, et à savoir où est chaque produit, en rayon comme en réserve. Il évite aussi le « je ne sais pas, demandez au patron ».</p>

<h2>Créer le plan dans GestiMarket</h2>
{ul("<strong>Dessiner librement</strong> : posez les meubles à leurs dimensions (gondoles, étagères, frigos, vitrines, racks…), sur un ou plusieurs niveaux.",
    "<strong>Partir du plan du bâtiment</strong> : mettez la photo ou le PDF du plan en fond, recalez-le avec une mesure connue, puis placez les meubles dessus.",
    "<strong>Générer un plan</strong> : donnez les dimensions de la salle et le côté de l'entrée, GestiMarket propose une disposition complète, avec un aperçu avant de valider.",
    "GestiMarket signale une allée de moins de 0,90 m.",
    "Restaurants, pâtisseries et bars ont aussi les tables, chaises et meubles de cuisine.",
    "Les <strong>versions du plan</strong> gardent une disposition (par exemple « Avant les fêtes ») pour y revenir plus tard.")}

<h2>Ranger les produits, puis les retrouver</h2>
{ul("Chaque produit est rangé dans un meuble, à un <strong>étage du meuble</strong> et dans une <strong>case</strong> ; il peut avoir une place en rayon et une en réserve.",
    "<strong>Localiser un produit</strong> (Ctrl + K) : le meuble clignote sur le plan, la 3D montre le chemin depuis l'entrée, et la visite marche jusqu'au meuble.",
    "Le plan se colore selon l'état du stock (rupture, stock bas, bientôt périmé) ou selon les ventes de chaque meuble.")}
<p>Voir la démo en vidéo : <a href="/plan-3d/">le plan 2D et 3D de GestiMarket</a>.</p>
""",
        faq=[("Le plan 3D est-il obligatoire pour utiliser la caisse ?",
              "Non. La caisse et le stock marchent sans plan. Le plan s'ajoute quand vous voulez."),
             ("Peut-on dessiner une boutique sur plusieurs étages, avec une réserve ?",
              "Oui. Le plan a plusieurs niveaux (rez-de-chaussée, étage, réserve) et un produit peut avoir plusieurs places."),
             ("La 3D marche-t-elle sur un petit téléphone ?",
              "Oui, en qualité « Simple », choisie d'office sur téléphone. Si la 3D reste lente, le plan vu de dessus est proposé.")],
        lies=["faire-inventaire-superette", "gerer-stock-boutique", "commandes-a-l-avance-acompte"],
    ),
    # ─────────────────────────────────────────────────────────────────────────────
    dict(
        slug="choisir-logiciel-caisse-mali",
        icone="store",
        titre="Choisir un logiciel de caisse au Mali : 10 questions à poser · Guide GestiMarket",
        h1="Choisir un logiciel de caisse au Mali : les 10 questions à poser",
        court="Sans Internet, appareils, mobile money, crédit, stock, données, prix total en FCFA : la liste avant d'acheter.",
        description="Choisir un logiciel de caisse au Mali, au Sénégal ou en Côte d'Ivoire : 10 questions à poser avant "
                    "d'acheter (Internet, mobile money, crédit, stock, données, prix en FCFA) et les réponses de GestiMarket.",
        chapo="Avant de payer, posez ces questions au vendeur. Elles valent pour tous les logiciels, GestiMarket compris : ses réponses sont à la fin.",
        image="caisse.jpg",
        partage="partage-tarifs.jpg",
        bref=["Marche-t-il sans Internet, sur les appareils que vous avez déjà ?",
              "Accepte-t-il le mobile money de vos clients et le crédit ?",
              "Combien coûte-t-il vraiment sur 12 mois : abonnement, installation, matériel ?",
              "Où sont vos données, et que se passe-t-il si vous arrêtez de payer ?"],
        corps=f"""
<h2>Les 10 questions</h2>
{ol("<strong>Marche-t-il sans Internet ?</strong> Les coupures arrivent : la caisse doit continuer à vendre.",
    "<strong>Sur quels appareils ?</strong> Pouvez-vous commencer avec votre téléphone, puis ajouter un PC ?",
    "<strong>Combien de caisses ?</strong> Et à quel prix pour chaque caisse en plus ?",
    "<strong>Quels paiements ?</strong> Espèces avec la monnaie, Orange Money, Wave, Moov, compte client, plusieurs moyens pour une même vente.",
    "<strong>Le crédit client ?</strong> Un plafond par client, les versements, un relevé.",
    "<strong>Le stock ?</strong> Alertes de rupture et de péremption, vente au carton et à l'unité, inventaire.",
    "<strong>Le contrôle du personnel ?</strong> Un identifiant par employé, des codes PIN pour les remises et les annulations, un journal de qui fait quoi.",
    "<strong>Vos données ?</strong> Où sont-elles, sont-elles sauvegardées chaque jour, et peut-on les récupérer ?",
    "<strong>Le prix total ?</strong> Abonnement, frais de mise en place, matériel obligatoire, et ce qui se passe si vous arrêtez de payer.",
    "<strong>L'aide ?</strong> En français, par WhatsApp, avec un manuel, une démonstration et un essai gratuit avant de payer.")}

<h2>Comparer les prix sur 12 mois</h2>
<p>Les logiciels de caisse se vendent de façons très différentes : licence à payer une fois, abonnement mensuel, frais d'installation, matériel imposé. Pour comparer, calculez le coût sur 12 mois : <strong>abonnement × 12 + installation + matériel obligatoire</strong>.</p>

<h2>Les réponses de GestiMarket</h2>
<div class="tablewrap"><table class="t">
  <tr><th>Question</th><th>GestiMarket</th></tr>
  <tr><td>Sans Internet</td><td>Oui : ventes, stock, clients, plan et rapports. Plusieurs caisses sur le Wi-Fi de la boutique.</td></tr>
  <tr><td>Appareils</td><td>PC Windows 10 ou 11, téléphones et tablettes Android 7 ou plus récents, TV Android comme écran client, iPhone et iPad par Safari.</td></tr>
  <tr><td>Caisses</td><td>1 poste (STARTER), 3 postes (PRO), 10 postes (BUSINESS).</td></tr>
  <tr><td>Paiements</td><td>Espèces, Orange Money, Wave, Moov et d'autres opérateurs, QR PI-SPI, carte, compte client, bonus de fidélité, plusieurs moyens pour une vente.</td></tr>
  <tr><td>Crédit</td><td>Plafond par client, versements, fonds déposés, relevé de compte.</td></tr>
  <tr><td>Stock</td><td>Alertes de rupture et de péremption, carton et unité, couleurs et tailles, inventaire, réceptions fournisseurs.</td></tr>
  <tr><td>Personnel</td><td>Rôles (administrateur, gestionnaire, caissier), codes PIN, journal d'activité.</td></tr>
  <tr><td>Données</td><td>Gardées dans la boutique, jamais chez Eden Dev. Sauvegarde automatique chaque jour, chiffrée au choix.</td></tr>
  <tr><td>Prix</td><td>STARTER 5 000, PRO 18 000, BUSINESS 50 000 FCFA par mois. Téléchargement gratuit, pas de frais de mise en place, 14 jours d'essai.</td></tr>
  <tr><td>Fin d'abonnement</td><td>Lecture seule : les données restent consultables, rien n'est perdu.</td></tr>
  <tr><td>Aide</td><td>Eden Dev, au Mali : WhatsApp, téléphone, e-mail, manuel en PDF. En français et en anglais.</td></tr>
</table></div>
<p>Détails : <a href="/tarifs/">tarifs</a>, <a href="/fonctionnement/">fonctionnement</a>, <a href="/faq/">questions fréquentes</a>.</p>
""",
        faq=[("Combien coûte un logiciel de caisse au Mali ?",
              "Les prix dépendent du modèle de vente (licence, abonnement, installation, matériel). GestiMarket coûte 5 000 FCFA par mois pour un poste, "
              "18 000 FCFA pour 3 postes et 50 000 FCFA pour 10 postes, sans frais de mise en place."),
             ("Peut-on essayer un logiciel de caisse avant de payer ?",
              "Avec GestiMarket, oui : chaque nouvelle installation a 14 jours d'essai de la formule PRO, même sans Internet et sans créer de compte."),
             ("Faut-il acheter du matériel ?",
              "Pas pour GestiMarket : un téléphone Android suffit. Une douchette, une imprimante de tickets, un tiroir-caisse ou une TV comme écran client peuvent s'ajouter.")],
        lies=["caisse-sans-internet", "orange-money-wave-caisse", "gerer-stock-boutique"],
    ),
    # ─────────────────────────────────────────────────────────────────────────────
    dict(
        slug="commandes-a-l-avance-acompte",
        icone="tag",
        titre="Commandes à l'avance et acomptes : pâtisserie, traiteur, restaurant · Guide GestiMarket",
        h1="Commandes à l'avance et acomptes : pâtisserie, traiteur, restaurant",
        court="Noter la commande, l'acompte, la date de retrait, préparer, prévenir le client et gérer les annulations.",
        description="Gérer les commandes à l'avance d'une pâtisserie, d'un traiteur ou d'un restaurant : ce que doit contenir la "
                    "commande, l'acompte, la préparation, le retrait, le message au client et les annulations.",
        chapo="Gâteau d'anniversaire, plateau pour une fête, repas de fin d'année : bien noter la commande et l'acompte évite les oublis et les disputes au retrait.",
        image="caisse.jpg",
        partage="partage-accueil.jpg",
        bref=["Tout noter tout de suite : client, téléphone, date et heure de retrait, détails, photo du modèle.",
              "Demander un acompte et l'inscrire avec la commande.",
              "Garder le prix convenu jusqu'au retrait.",
              "Prévenir le client quand c'est prêt, et fixer à l'avance la règle d'annulation."],
        corps=f"""
<h2>Ce qu'une commande doit contenir</h2>
{ul("Le <strong>client</strong> et son téléphone (WhatsApp de préférence).",
    "La <strong>date et l'heure de retrait</strong>, ou de livraison avec l'adresse.",
    "Chaque article, avec ses précisions (« écrire Joyeux anniversaire », « sans piment »).",
    "Une description et, si possible, une <strong>photo du modèle</strong>.",
    "Le <strong>prix convenu</strong> et l'<strong>acompte</strong> versé.")}

<h2>L'acompte</h2>
<p>L'acompte engage le client et couvre une partie des achats de matières premières. Pour un article fait sur mesure, il est courant de demander une bonne partie du prix. Annoncez dès la commande ce qui arrive en cas d'annulation : acompte gardé sur le compte du client, rendu, ou gardé par la boutique.</p>

<h2>Préparer sans rien oublier</h2>
<p>Donnez à la cuisine ou au laboratoire une fiche de préparation sans les prix, avec la photo. Regardez chaque matin les commandes du jour et du lendemain, et additionnez les quantités à préparer.</p>

<h2>Le retrait</h2>
<p>Reprenez la commande, déduisez l'acompte, encaissez le reste et donnez le ticket. Prévenir le client dès que c'est prêt évite les commandes oubliées dans le frigo.</p>

<h2>Avec GestiMarket</h2>
{ul("Menu <strong>Commandes à l'avance</strong>, ou en caisse le bouton <strong>Mettre en commande</strong>, qui reprend le panier.",
    "Client (créé avec son téléphone WhatsApp), date et heure de retrait, livraison et adresse, produits ou <strong>article sur mesure</strong> avec son prix, note sur chaque ligne, description et photo du modèle.",
    "Le <strong>prix est figé</strong> à la commande : s'il change avant le retrait, la commande garde son prix.",
    "L'<strong>acompte</strong> (espèces ou paiement mobile) entre dans la caisse du jour où il est reçu. On peut en ajouter un autre plus tard.",
    "<strong>Bon de commande</strong> pour le client, <strong>fiche de préparation</strong> sans prix pour la cuisine, et <strong>liste à préparer</strong> qui additionne les quantités.",
    "Onglets Aujourd'hui, Demain, À venir, En retard et Prêtes. <strong>Prévenir</strong> ouvre WhatsApp avec un message prêt pour le client.",
    "<strong>Retrait</strong> en caisse : l'acompte est déduit, le reste s'encaisse en espèces, en paiement mobile ou sur le compte du client.",
    "<strong>Annulation</strong> avec un motif : l'acompte est laissé sur le compte du client, rendu, ou gardé par la boutique (code PIN d'un responsable pour rendre ou garder).")}
""",
        faq=[("L'acompte est-il compté dans la caisse du jour ?",
              "Oui. Dans GestiMarket, l'acompte entre dans la caisse et le rapport Z du jour où il est reçu, et reste réservé à la commande."),
             ("Que se passe-t-il si le prix change avant le retrait ?",
              "La commande garde le prix du jour où elle a été prise."),
             ("Le client annule : que devient l'acompte ?",
              "Il est au choix laissé sur le compte du client, rendu, ou gardé par la boutique. Rendre ou garder l'acompte demande le code PIN d'un gestionnaire ou de l'administrateur.")],
        lies=["vente-a-credit-dettes-clients", "organiser-rayons-plan-magasin", "orange-money-wave-caisse"],
    ),
]
