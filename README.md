# gestimarket.shop

Site d'Eden Dev pour GestiMarket : présentation, vidéo, téléchargements, et page des **liens personnels**
envoyés aux boutiques depuis la Console Eden Dev (1.4, page « Téléchargements »).

| Adresse | Rôle |
|---|---|
| `/` | Présentation : plan 3D, fonctions, captures, vidéo (`video/GestiMarket_presentation.mp4`), tarifs, installation |
| `/plan-3d/`, `/tarifs/`, `/fonctionnement/`, `/faq/` | Plan 2D/3D (démo en vidéo : `video/GestiMarket_demo_3D.mp4`), formules, appareils/réseau/hors ligne/sécurité/sauvegardes, questions fréquentes |
| `/logiciel-caisse-boutique/` etc. | 4 pages par type de commerce (boutique, supérette, magasin spécialisé, dépôt) |
| `/llms.txt`, `/robots.txt`, `/sitemap.xml` | Fiche pour les assistants IA, robots (IA autorisées, `/t/` fermé), plan du site |
| `/00dce46399701ce038f4389d8470038e.txt` | Clé IndexNow (publique) : signaler les pages modifiées à Bing et aux autres moteurs |
| `/telecharger/` | Dernière version : `releases/latest/download/GestiMarket_windows_setup.exe` et `GestiMarket_android.apk` (noms fixes, publiés par la CI de GestiMarket depuis la 0.37) |
| `/t/?c=CODE` | Lien personnel : `gm_link_open` (ouverture comptée, lien expiré ou annulé refusé), puis `gm_link_download` à chaque téléchargement, puis le fichier sur GitHub |
| `/t/CODE` | Même chose (redirigé par `404.html`) |

Pages statiques, sans programme à fabriquer ni police externe ; JavaScript lisible par les anciens Android
(Chrome 70). Seule la clé **publique** de Supabase est utilisée (fonctions `gm_link_open` et `gm_link_download`
ouvertes à tous) ; aucune autre donnée n'est lue.

## Modifier les pages

Les pages ci-dessus (sauf `/telecharger/`, `/t/` et `404.html`, écrites à la main) sont **générées** :
modifier `outils/generer_site.py`, puis `python outils/generer_site.py`. Il écrit aussi `sitemap.xml`,
`robots.txt`, `llms.txt` et remet le menu de `/telecharger/` à jour. Chaque page a ses données structurées
(JSON-LD : Organization, SoftwareApplication avec les prix en XOF, FAQPage, fil d'Ariane).

Règles : n'annoncer que ce que GestiMarket fait vraiment ; images = vraies captures de l'application
(`assets/img/`, boutique de démonstration) ; aucun faux témoignage.

## Publication (GitHub Pages)

1. Dépôt public `lasscientifique/gestimarket-site`, branche `main`.
2. Settings → Pages → Build and deployment → Source : **Deploy from a branch**, `main`, dossier `/ (root)`.
3. Custom domain : `gestimarket.shop` (fichier `CNAME`), puis **Enforce HTTPS** quand GitHub l'a permis.
4. DNS chez Cloudflare : les enregistrements du fichier `gestimarket-site_DNS_Cloudflare.txt` (A et AAAA de GitHub
   Pages, `www` vers `lasscientifique.github.io`), en **DNS only** (nuage gris).

Chaque envoi sur `main` met le site à jour en une minute environ.
