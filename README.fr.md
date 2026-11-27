# Réglages Anycubic Kobra S1 + Rinkhals

[English](README.md) · Français

Ce qui tourne sur notre Anycubic Kobra S1 Combo avec [Rinkhals](https://github.com/rinkhals-community/Rinkhals) : un démarrage plus rapide sans `G9111`, des presets OrcaSlicer, des réglages d'imprimante, quelques macros pratiques, et les pièges rencontrés en route.

On ne touche ni au code de Rinkhals ni au micrologiciel d'Anycubic. Les réglages de l'imprimante passent par les fichiers prévus par Rinkhals (`printer.custom.cfg`, `moonraker.custom.conf`) ; le démarrage se règle dans le trancheur.

Essayé avec : Kobra S1 Combo + ACE Pro, buse laiton 0,4, micrologiciel Anycubic 2.7.2.1, Rinkhals 20260901_01, OrcaSlicer 2.4.2.

> Ces valeurs marchent sur notre machine. Lisez chaque partie avant de vous en servir, gardez une copie de vos fichiers, et utilisez-les à vos risques.

## Résultats mesurés

Mesures du 02.10.2026, avec [`tools/trace.py`](tools/trace.py), un enregistreur qui lit Moonraker toutes les 0,4 s (servez-vous-en pour mesurer votre imprimante). Le « temps jusqu'à la première couche » court du passage de l'imprimante en *printing* jusqu'au moment où la buse extrude au-dessus du plateau, sous Z 0,6 mm.

| Démarrage | Temps jusqu'à la 1re couche | Conditions |
|---|---|---|
| Anycubic d'origine (`G9111`) | **7:19** | test de 1re couche en PETG, plateau à 57 °C au départ |
| Démarrage RAPIDE (ce dépôt) | **4:04** | Benchy PETG, plateau à 47 °C au départ, version 2.3 du démarrage |
| Démarrage RAPIDE, autres essais | 4:54 à 5:25 | selon la température du plateau au départ (33 à 61 °C) et la purge |

Durée d'impression, Benchy en PLA, même imprimante :

| Réglage d'impression | Impression | Total |
|---|---|---|
| 0.20 Reliable + brim | 50:30 | 54:18 |
| 0.20 ULTRA PLA | **36:25** | **39:35** (−27 %) |

L'essentiel du gain ULTRA vient de deux réglages : des surplombs à 50/30/10 au lieu de 30/20/10, et un temps minimum par couche de 4 s au lieu de 8 s.

Où partait le temps avec `G9111` (environ 2:30 perdues sur notre imprimante) :
- deux mesures automatiques du Z offset (LeviQ) qui échouent toujours sur notre plateau **Funssor** (« Abnormal exit ») ; avant le plateau Funssor, avec le plateau d'origine, lancer une impression prenait aussi environ 8 minutes sur notre imprimante (constaté, pas enregistré) ;
- un cycle de buse 210 → 140 → 255 °C ;
- une double purge de 2 × 104 mm, parce qu'Orca renvoie un `T` après `G9111`.

## Contenu

| Fichier | Rôle | Pour |
|---|---|---|
| [`orca/start_fast.gcode`](orca/start_fast.gcode) | démarrage RAPIDE sans `G9111` | toute Kobra S1 |
| [`orca/end.gcode`](orca/end.gcode) | fin d'impression : plateau descendu de 100 mm, purge au-dessus de la chute, essuyage à chaud | toute Kobra S1 |
| [`orca/postprocess_kobra.py`](orca/postprocess_kobra.py) | retire le premier changement d'outil en double d'Orca (seconde purge) | toute Kobra S1 |
| [`orca/install_presets.py`](orca/install_presets.py) | installe les presets Orca ci-dessous | toute Kobra S1 |
| [`printer.custom.cfg`](printer.custom.cfg) | maillage 7 × 7, palpage soigné, ACE plus rapide, purge de chargement, 6 macros | toute Kobra S1 |
| [`moonraker.custom.conf`](moonraker.custom.conf) | 10 connexions Moonraker au lieu de 5 | toute Kobra S1 |
| [`funssor/printer.custom.funssor.cfg`](funssor/printer.custom.funssor.cfg) | régulation de chauffe du plateau, course en Z | **plateau alu Funssor seulement** |
| [`tools/trace.py`](tools/trace.py) | enregistre une impression depuis Moonraker dans un fichier CSV, pour mesurer vos propres temps | toute Kobra S1 |

Les commentaires des fichiers de réglages et les noms des presets sont en anglais.

## Le démarrage RAPIDE

[`orca/start_fast.gcode`](orca/start_fast.gcode) remplace `G9111`. Il s'appuie sur le « newStartcode V4 » de Kreativling et theMechanic, et sur le « STARTCODE V4 ohne G9111 » de Spegeli (forum drucktipps3d) :

1. Le plateau chauffe d'abord, pendant que la buse attend au-dessus de la chute à la température d'impression − 40 °C (185 °C au plus) : les résidus coulent dans la chute.
2. Essuyage à chaud sur la brosse en silicone, refroidissement au ventilateur jusqu'à 141 °C, dernier essuyage.
3. Une seule prise d'origine en Z, buse propre et plateau déjà chaud (la plaque a fini de se dilater).
4. Le maillage enregistré est chargé au lieu d'être remesuré.
5. Chauffe finale au-dessus de la chute, un seul chargement ACE par `T[initial_tool]`, essuyage, ligne de purge le long du bord avant.

Avant de vous en servir :
- **Il faut un maillage enregistré sous le nom `default`.** Sur notre imprimante, il est rangé dans `printer_mutable.cfg` ; vérifiez-le dans Fluidd (Height map). Si le plateau change, refaites le nivellement.
- Réglez le **script de post-traitement**, sinon Orca envoie un second `T` et vous avez une seconde purge.
- **Calibrez votre première couche** avec le Z offset d'Orca (voir les [pièges](#pièges)).

Astuce : lancez la macro `PREHEAT_PETG` (ou `PREHEAT_PLA`) pendant que vous préparez l'impression dans Orca. Ça évite presque toute l'attente de chauffe du plateau : environ −1:45 en PETG, estimé, pas mesuré seul.

## Presets Orca

Lancez [`orca/install_presets.py`](orca/install_presets.py), Orca fermé :

```
python install_presets.py            # plateau d'origine : Z offset 0, à calibrer
python install_presets.py --funssor  # plateau Funssor : notre Z offset (-0.02)
```

Il faut OrcaSlicer 2.4.2 avec les profils système « Anycubic Kobra S1 0.4 nozzle » : chaque preset ne garde que ses différences avec eux. Le script marche sous Windows, macOS et Linux, et règle le script de post-traitement tout seul. Dans Orca, saisissez l'adresse de votre imprimante dans les réglages de l'imprimante (Rinkhals expose l'API OctoPrint par Moonraker).

| Preset | Usage |
|---|---|
| Imprimante « Kobra S1 Rinkhals - FAST start » | démarrage RAPIDE, fin d'impression, pas de `T` initial |
| 0.20 Reliable | PETG et pièces courantes : accélérations 6000 (paroi extérieure 3000), paroi extérieure 150 mm/s, surplombs lents, 1re couche à 25 mm/s |
| 0.20 Reliable + brim | pareil, avec un brim de 5 mm pour les petites bases |
| 0.20 Fast | PLA : 2 parois, 200/300 mm/s, accélérations 10000 (paroi extérieure 5000) |
| 0.20 ULTRA PLA | PLA seulement, avec « PLA - ULTRA FAST » : remplissage jusqu'à 450 mm/s, plafonné par le débit de 21 mm³/s |
| PETG, PETG PEI lisse (colle), PLA, PLA ULTRA FAST, PLA-CF, ASA | profils de filament, avec températures par plaque (PEI texturé, PEI lisse, holo) |

Les accélérations suivent l'input shaper mesuré sur notre imprimante (X 79,2 Hz 3hump_ei, Y 48,2 Hz ei). « PLA - ULTRA FAST » tourne à 225 °C et 21 mm³/s, un débit jamais testé sur la S1 : si les parois sont ternes ou creuses, redescendez à 18.

## Réglages de l'imprimante (`printer.custom.cfg`)

| Réglage | Origine | Ici |
|---|---|---|
| Maillage du plateau | 5 × 5, lagrange | 7 × 7, bicubique (un point au centre du plateau) |
| Palpage : vitesse / vitesse finale / remontée | 4 / 4 / 4 | 3 / 2 / 5 |
| Palpage : mesures / tolérance | 2 / 0,04 | 3 / 0,03 |
| ACE : chargement / recul | 30 / 20 | 60 / 70 |
| Ancien ACE : recul | 15 | 60 |
| Purge au premier chargement (`flush_multiplier`) | 1,5 | 1,0 (2 × 70 mm au lieu de 2 × 104) |

Le palpage et le maillage visent la précision, pas la vitesse. Pour repère, après réglage des vis du plateau, nos coins sont à moins de 0,04 mm et le maillage 7 × 7 couvre 0,126 mm (plaque holo, 65 °C, 10 min de chauffe). Les vitesses de l'ACE viennent de MPC561 sur le forum drucktipps3d ; nous n'avons pas mesuré leur effet sur le temps. Surveillez les premiers chargements, et baissez-les si l'ACE saute ou broute. Sur notre imprimante, le micrologiciel garde aussi `flush_multiplier` dans `/userdata/app/gk/config/ams_config.cfg` ; les deux sont à 1,0.

### Macros

G-code simple (pas de Jinja, que GoKlipper ne gère pas de façon sûre). Elles ne prennent l'origine qu'en X et Y, jamais en Z : la prise d'origine en Z palpe le centre du plateau, où une pièce peut se trouver. Si le Z n'a pas encore son origine, le dernier mouvement en Z échoue avec « Must home axis first », sans conséquence. L'écran de l'imprimante n'affiche pas les messages `M117`, seul Fluidd les montre.

- `MAINTENANCE_POSITION` : plateau en bas, tête devant au centre
- `NOZZLE_CLEAN` : buse à 240 °C, tête devant, plateau en bas (brosse en laiton seulement)
- `PLATE_CHANGE` : plateau en bas, tête à l'arrière
- `PREHEAT_PLA` : 210 °C / 60 °C
- `PREHEAT_PETG` : 240 °C / 75 °C
- `COOL_DOWN` : chauffes et ventilateur de pièce coupés

### Pourquoi 10 connexions Moonraker

Rinkhals limite Moonraker à 5 connexions pour économiser la mémoire. Quelques onglets Fluidd, OctoEverywhere et une app sur le téléphone suffisent à les remplir, et le client suivant est refusé (« Maximum Number of Websocket Connections Reached »). Notre imprimante tourne sans souci à 10 depuis novembre 2026. Nous avons aussi coupé Mainsail, mDNS et Remote Display dans Rinkhals pour gagner de la mémoire (Fluidd suffit).

## Installer les réglages de l'imprimante

Pas besoin de SSH.

1. Ouvrez Fluidd ou Mainsail, puis **Configuration**.
2. Ouvrez `printer.custom.cfg` (ou `moonraker.custom.conf`) et téléchargez-en d'abord une copie.
3. Collez les blocs voulus **à la fin** du fichier, puis enregistrez.
4. Redémarrez l'imprimante : Rinkhals fusionne ces fichiers au démarrage.
5. Vérifiez le résultat dans `printer.generated.cfg` et `moonraker.generated.conf`.

Pour annuler un changement, supprimez son bloc et redémarrez.

## Plateau alu Funssor

<img src="images/funssor-bed-kit.jpg" alt="Kit plateau alu Funssor pour Kobra S1 : plaque d'aluminium de 8 mm, feuille magnétique, chauffe silicone 1000 W et ressorts" width="320" align="right">

Le fichier [`funssor/`](funssor/printer.custom.funssor.cfg) ne vaut que pour le plateau Funssor : plaque d'aluminium de 8 mm, chauffe silicone 1000 W sur le secteur, sonde NTC3950, 4 vis à ressorts. Il pose la régulation de chauffe mesurée sur notre plateau à 65 °C, et ramène la course en Z à 247 mm (253 d'origine) parce que la plaque est plus épaisse. Faites votre propre `PID_CALIBRATE HEATER=heater_bed TARGET=65` et gardez vos valeurs : chaque plateau est un peu différent.

Avec ce plateau, les ressorts cèdent un peu au palpage : le zéro mesuré se trouve sous la vraie surface. Notre première couche est juste avec un Z offset Orca de −0,02 (`install_presets.py --funssor`).

<br clear="right">

## Pièges

- **N'utilisez jamais `TEMPERATURE_WAIT` dans un fichier G-code.** Sous GoKlipper, la commande ne rend jamais la main : l'impression se fige et ne peut plus être annulée. Seuls un arrêt d'urgence et une coupure de courant en sortent.
- **`SET_GCODE_OFFSET` dans un fichier d'impression est ignoré** ([rinkhals-community #156](https://github.com/rinkhals-community/Rinkhals/issues/156)) ; envoyé en direct depuis Fluidd, il marche. Réglez la hauteur de première couche avec le Z offset d'Orca.
- **Chargement automatique de Rinkhals** ([#464](https://github.com/rinkhals-community/Rinkhals/issues/464)) : sans filament chargé, Rinkhals charge un emplacement dès que la buse atteint la cible − 10 °C (190 °C ou plus), puis le `T` du fichier purge une seconde fois. Le démarrage RAPIDE garde la température de nettoyage sous 190 °C pour l'éviter.
- **Les fichiers de test générés** ne doivent pas recopier la ligne `; referenced_tools` d'un autre fichier, sinon le mauvais emplacement est chargé.
- **Protection anti-boucle :** si un démarrage de Rinkhals est interrompu, le suivant lance le micrologiciel d'origine (port 80 seul, pas de SSH). Pour revenir, posez un fichier vide nommé `.enable-rinkhals` à la racine d'une clé USB, démarrez avec, puis supprimez ce fichier de la clé.
- **Après une annulation**, attendez environ 2 minutes (coupe du filament et recul de l'ACE) avant de lancer une macro : la fin de l'annulation coupe les chauffes. `print_stats.state` repasse aussi un instant par *printing* pendant cette séquence : les scripts qui attendent la fin doivent en tenir compte.
- **Fin d'impression :** après la descente du plateau par notre G-code de fin, le micrologiciel le remonte à Z 2-4 pour les mouvements de son couteau. On ne peut pas l'en empêcher.
- **Processeur à un seul cœur :** les presets utilisent une résolution G-code de 0,02 et pas d'arc fitting, pour éviter « Timer too close ».

## Suivre ses bobines avec Spool Master

<img src="images/spool-master-workshop.png" alt="Spool Master affichant une Kobra S1 avec ses quatre emplacements ACE et la bobine chargée dans chacun" width="300" align="right">

Nous développons [Spool Master](https://engageengine.ch/en/spool-master.html), une app de gestion de stock de filament pour iPhone et Android, qui connaît bien la Kobra S1 sous Rinkhals :

- elle se connecte à Moonraker sur votre réseau et montre les quatre emplacements de l'ACE avec la bobine chargée dans chacun ;
- après chaque impression, elle retire le filament utilisé de la bonne bobine, emplacement par emplacement, d'après le G-code ;
- elle affiche l'avancement, la caméra et le séchoir de l'ACE, et vous prévient quand une impression se termine, se met en pause ou échoue ;
- elle lit les puces NFC des bobines Anycubic : un scan suffit pour ajouter une bobine au stock ;
- un relais facultatif à la maison (Docker) garde tout ça actif quand vous êtes dehors.

Gratuite à télécharger :

[<img src="https://tools.applemediaservices.com/api/badges/download-on-the-app-store/black/fr-fr?size=250x83" alt="Télécharger dans l'App Store" height="50">](https://apps.apple.com/app/id6757678949)
[<img src="https://play.google.com/intl/en_us/badges/static/images/badges/fr_badge_web_generic.png" alt="Disponible sur Google Play" height="50">](https://play.google.com/store/apps/details?id=com.engagengine.nfc_anycubic)

<br clear="right">

## Merci

- À [Rinkhals](https://github.com/rinkhals-community/Rinkhals), aujourd'hui maintenu par sa communauté (dépôt actuel : [rinkhals-community/Rinkhals](https://github.com/rinkhals-community/Rinkhals)), et à [jbatonnet](https://github.com/jbatonnet), qui l'a créé. Sans eux, rien de tout ça n'existerait. Documentation : [rinkhals-community.github.io/Rinkhals](https://rinkhals-community.github.io/Rinkhals/).
- Sur le forum drucktipps3d : à Spegeli, Kreativling et theMechanic pour le démarrage sans `G9111`, à MPC561 pour les valeurs de l'ACE et les limites d'input shaper, et aux utilisateurs Funssor qui ont partagé leurs réglages de palpage.
- À si1m4ri11i0n et Ridethesky pour l'idée de l'essuyage de la buse.

## À voir aussi : Elegoo Centauri Carbon

Vous imprimez sur une Elegoo Centauri Carbon ? [PandaWorks Studios](https://github.com/Ganja-Panda/Elegoo-Centauri-Carbon-Series) partage des profils d'imprimante, de filament et de réglages d'impression testés avec soin pour la série Centauri Carbon, ainsi qu'une bibliothèque HueForge pour les couleurs de PLA Elegoo. Chaque réglage est vérifié sur de vraies impressions : un excellent point de départ.

## Licence

[MIT](LICENSE). Sans lien avec Anycubic, Rinkhals ni Elegoo.
