static/images/README_IMAGES.txt
==================================

Ce dossier contient des images PLACEHOLDER générées automatiquement,
uniquement destinées à valider la mise en page. À remplacer par de vraies
photos avant la mise en production.

Où sont-elles référencées ?
----------------------------
Les chemins des images de plats/recettes sont stockés dans les fichiers
Excel (database/plates.xlsx et database/recipes.xlsx), colonne "image",
sous la forme : static/images/plates/xxx.jpg ou static/images/recipes/xxx.jpg

Le logo et l'image du hero sont utilisés directement dans les templates
(templates/index.html) : static/images/placeholders/hero_placeholder.jpg
et logo_placeholder.png.

Comment remplacer une image
-----------------------------
1. Déposez votre nouvelle image dans static/images/plates/ (ou /recipes/,
   ou /placeholders/), avec le format de votre choix (jpg, png, webp...).
2. Ouvrez le fichier .xlsx correspondant (plates.xlsx ou recipes.xlsx) et
   mettez à jour la colonne "image" avec le nouveau chemin
   (ex: static/images/plates/filet_de_bar.jpg).
3. Committez et poussez :
     git add .
     git commit -m "maj photo plat X"
     git push
   Vercel redéploie automatiquement.

Recommandations
------------------
- Format paysage, ratio ~4:3 pour les cartes plats/recettes.
- Poids conseillé : sous 300 Ko par image (compressez avant import) pour
  des temps de chargement rapides.
- Nommez vos fichiers sans espaces ni accents (ex: filet_de_bar.jpg).
