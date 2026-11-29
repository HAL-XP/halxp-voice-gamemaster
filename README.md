# Table du maître du jeu

Une table de jeu de rôle pour jouer en famille ou entre amis, à la maison : un maître du jeu tenu par un modèle de langage (Claude),
qui **parle** (voix des personnages, musique, bruitages), une **carte tactique** avec figurines 3D, effets de sorts et d'armes,
et un téléphone ou un ordinateur par joueur sur le wifi de la maison.

Compatible avec les règles de la cinquième édition, version 2024, **dans leur partie libre** : le System Reference Document 5.2.1
(voir `NOTICE.md`). Projet indépendant, sans lien avec Wizards of the Coast.

Fourni :
- une campagne originale en cinq chapitres, « Les Trois Vagues », et deux aventures courtes (« Le Phare de Brumesel », « La Cave du Fanal ») ;
- une vingtaine de cartes peintes, leurs objets à manipuler (portes, coffres, leviers, brasiers…), une carte du monde et ses voyages ;
- la création de personnage guidée sur les options du SRD, la montée de niveau, l'inventaire, les sorts ;
- le combat sur grille : tours, actions, réactions, jets de dés en 3D, concentration et jets contre la mort tenus par la table ;
- le MJ en français (les textes et les écrans sont en français).

## Installer

1. **Python 3.11 ou plus récent**, puis dans ce dossier :
   ```
   pip install -r requirements.txt
   ```
2. **Le maître du jeu.** Deux possibilités :
   - **Claude Code** (le programme `claude` en ligne de commande), connecté à **votre propre** compte Claude : c'est le moteur par défaut.
     Installez-le (https://docs.anthropic.com/claude-code), lancez `claude` une fois pour vous connecter.
   - **Une clé d'API Anthropic**, payée à l'usage : créez un fichier `.credentials` à la racine avec la ligne
     `DND_ANTHROPIC_API_KEY=...`, et mettez `"moteur": "anthropic-api"` dans `data/config.json`.
   Ordre de grandeur mesuré sur nos parties avec le modèle Opus : 3 à 6 dollars de l'heure au tarif de l'API.
3. **La voix.** Par défaut, les voix Edge (gratuites, en ligne). Pour des voix ElevenLabs, ajoutez `ELEVENLABS_API_KEY=...` dans `.credentials`.
4. **L'écoute des joueurs** (parler au lieu d'écrire) : Whisper tourne sur la machine, beaucoup plus vite avec une carte graphique NVIDIA.

## Lancer

```
python -m server.app
```
(ou `start_table.bat` sous Windows, `./start_table.sh` ailleurs).

Le serveur affiche deux adresses : `https://localhost:8443/` sur la machine, et `https://<adresse-wifi>:8443/` pour les téléphones
et les autres ordinateurs de la maison. Le certificat est fait sur place : le navigateur avertit la première fois, il faut l'accepter.

Sur le premier écran : créez les personnages, choisissez une aventure, cochez qui joue sur quel écran, et « Commencer ».

## Ce qui n'est pas fourni

- **Le contenu des livres de règles** hors SRD : la table ne connaît que ce que contient le SRD 5.2.1.

## Licences

- Le code : licence MIT (`LICENSE`).
- Le contenu de règles : SRD 5.2.1, Creative Commons Attribution 4.0 (`NOTICE.md`).
- Les sons (musiques, ambiances, bruitages) ont été générés pour ce projet ; quelques-uns l'ont été avec des modèles réservés à l'usage
  **non commercial** : ils sont marqués NC dans `audio/LICENSES.md`.
- Les polices Sofia Sans Condensed et Spectral : SIL Open Font License. three.js : MIT.
- Les illustrations, cartes et figurines ont été générées pour ce projet (FLUX et TRELLIS, via fal.ai) ; les aventures, le monde et les
  personnages non joueurs sont des créations originales.
