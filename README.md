# gestimarket.shop

Site d'Eden Dev pour GestiMarket : présentation, vidéo, téléchargements, et page des **liens personnels**
envoyés aux boutiques depuis la Console Eden Dev (1.4, page « Téléchargements »).

| Adresse | Rôle |
|---|---|
| `/` | Présentation et vidéo (`video/GestiMarket_presentation.mp4`, publicité de lancement en 720p) |
| `/telecharger/` | Dernière version : `releases/latest/download/GestiMarket_windows_setup.exe` et `GestiMarket_android.apk` (noms fixes, publiés par la CI de GestiMarket depuis la 0.37) |
| `/t/?c=CODE` | Lien personnel : `gm_link_open` (ouverture comptée, lien expiré ou annulé refusé), puis `gm_link_download` à chaque téléchargement, puis le fichier sur GitHub |
| `/t/CODE` | Même chose (redirigé par `404.html`) |

Pages statiques, sans programme à fabriquer ni police externe ; JavaScript lisible par les anciens Android
(Chrome 70). Seule la clé **publique** de Supabase est utilisée (fonctions `gm_link_open` et `gm_link_download`
ouvertes à tous) ; aucune autre donnée n'est lue.

## Publication (GitHub Pages)

1. Dépôt public `lasscientifique/gestimarket-site`, branche `main`.
2. Settings → Pages → Build and deployment → Source : **Deploy from a branch**, `main`, dossier `/ (root)`.
3. Custom domain : `gestimarket.shop` (fichier `CNAME`), puis **Enforce HTTPS** quand GitHub l'a permis.
4. DNS chez Cloudflare : les enregistrements du fichier `gestimarket-site_DNS_Cloudflare.txt` (A et AAAA de GitHub
   Pages, `www` vers `lasscientifique.github.io`), en **DNS only** (nuage gris).

Chaque envoi sur `main` met le site à jour en une minute environ.
