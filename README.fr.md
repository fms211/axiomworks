![AxiomWorks · Engineering from First Principles](assets/axiomworks.png)

[English](README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Deutsch](README.de.md) · **Français** · [Español](README.es.md) · [Português (Brasil)](README.pt-BR.md) · [Русский](README.ru.md)

# AxiomWorks

**Engineering from First Principles** · AxiomWorks by FMS · `1.0.0-alpha.1`

Avec AxiomWorks, vous pouvez rédiger dans Codex des instructions que le lecteur peut suivre et que l’équipe de relecture peut vérifier à partir du code source, des caractéristiques du matériel et des objectifs pédagogiques. L’outil couvre les logiciels, le matériel, l’enseignement de la robotique, les API et les SDK.

Cette version de développement s’exécute depuis le répertoire local `axiomworks`. Les exemples hors ligne nécessitent uniquement Python 3.11 ou une version ultérieure et sa bibliothèque standard. Aucun compte ni identifiant n’est requis.

[English PDF](docs/manuals/AxiomWorks-User-Guide-en.pdf) · [简体中文 PDF](docs/manuals/AxiomWorks-User-Guide-zh-CN.pdf) · [English Markdown](docs/guide.en.md) · [简体中文 Markdown](docs/guide.zh-CN.md)

## Essayer depuis le dépôt

Exécutez ces commandes à la racine du dépôt. L’exemple utilise un SDK fictif de lecture de capteurs.

```sh
python tools/aw.py doctor
python tools/aw.py plan "Vérifier la première mesure du guide de démarrage du SDK" --scenario S3 --mode I --research B --technical T2 --writing W2 --scope chapter
python tools/aw.py demo --out output/demo
python tools/aw.py verify
```

`doctor` vérifie l’environnement. `plan` prépare localement un plan de travail pour un chapitre. Transmettez ce plan et les documents à Codex pour lancer le travail. Après `demo`, ouvrez la page de relecture `output/demo/review.html`. La commande `verify` lance les contrôles du dépôt.

`demo` lit toujours le [rapport Kestrel](examples/review.json). Sélectionnez un problème, ajoutez une note et cliquez sur «导出决策» pour enregistrer les décisions dans un fichier JSON.

![Écran de révision hors ligne en chinois](assets/review.png)

**Exemples locaux** · [Mesure de la fréquence](plugins/axiomworks/skills/technical-visualization/assets/rate-lab.html) · [Composants bilingues](plugins/axiomworks/skills/documentation-frontend/assets/components/index.html) · [Guide de maintenance](CONTRIBUTING.md)

## Choisir un scénario

| Scénario | Exemple de demande dans une nouvelle tâche Codex |
| --- | --- |
| **S1** Créer | `$axiomworks Prépare un TP à partir de la fiche du capteur simulé. Indique une mesure attendue et prévois un exercice sur un échec de connexion.` |
| **S2** Étendre une gamme | `$axiomworks Compare les deux versions de la carte pédagogique. Regroupe les étapes communes et précise quel adaptateur exige la version B.` |
| **S3** Améliorer l’existant | `$axiomworks Confronte le guide de démarrage au code du SDK. Corrige uniquement la première mesure et indique la source de chaque correction.` |

Pour cibler un exemple de SDK, utilisez `$sdk-documentation-expert Vérifie les chemins d’importation et le type de retour dans la version indiquée du code. Relève les étapes à tester.`

| Paramètre | Choix |
| --- | --- |
| Collaboration | **I** coécriture · **II** validation par étapes · **III** autonomie dans le périmètre convenu |
| Recherche | **A** selon les besoins · **B** sources représentatives · **C** étude approfondie |
| Références techniques | **T1** documents · **T2** code source · **T3** livrables et vérifications autorisées |
| Rédaction | **W1** mise en page · **W2** révision du style · **W3** ajout de précisions · **W4** restructuration · **W5** nouvelle étude et conception complète |
| Visuels | **V1** annotations · **V2** dessins techniques · **V3** animation · **V4** interaction · **V5** simulation |

## Répartition du travail

La compétence principale `$axiomworks` (CORE) sélectionne les compétences spécialisées utiles parmi les 18 réparties en six groupes. Les 16 rôles comprennent la coordination A00 et les spécialistes A01-A15. A14 suit les instructions du point de vue du lecteur, puis A15 effectue la revue finale. L’environnement hôte fixe le nombre de rôles actifs en parallèle.

| Groupe | Résultat courant |
| --- | --- |
| A · Recherche | Sources liées aux versions et aux affirmations du texte |
| B · Ingénierie | Signatures de fonctions, interfaces et contraintes matérielles vérifiées |
| C · Rédaction et pédagogie | Procédures, exercices et résultats attendus |
| D · Illustrations et interfaces | Schémas annotés ou explication interactive |
| E · Qualité | Compte rendu de l’essai de lecture et liste des points à revérifier |
| F · Connaissances, livraison et rapport | Fichiers validés, synthèse des modifications et fiche pour la base de connaissances |

## Installer dans Codex

### Essai en environnement isolé

Vérifiez les chemins proposés avant d’installer dans un répertoire distinct, puis contrôlez l’état de l’installation.

```sh
python installer/install.py plan --home .local/sandbox
```

```sh
python installer/install.py install --home .local/sandbox
python installer/install.py status --home .local/sandbox
```

Après l’installation individuelle complète, les deux groupes doivent afficher zéro conflit.

```text
skills version 1.0.0-alpha.1 managed 19 conflicts 0
agents version 1.0.0-alpha.1 managed 15 conflicts 0
```

Essayez les opérations suivantes séparément. Une restauration suppose qu’une version antérieure soit disponible. Relancer `upgrade` avec la même version et un contenu identique ne crée aucun nouveau point de restauration.

- `python installer/install.py upgrade --home .local/sandbox`
- `python installer/install.py rollback --home .local/sandbox`
- `python installer/install.py uninstall --home .local/sandbox`

### Installation personnelle

Si vous omettez `--home`, le programme utilise votre répertoire personnel. Par défaut, il place 19 compétences dans `~/.agents/skills/` et 15 rôles spécialisés dans `~/.codex/agents/`. Vérifiez le plan avant l’installation.

```sh
python installer/install.py plan
```

```sh
python installer/install.py install
python installer/install.py status
```

### Installation par extension locale

Choisissez un seul mode d’installation des compétences. Avec une version de Codex CLI qui prend en charge les extensions, enregistrez le [catalogue local](.agents/plugins/marketplace.json), installez l’extension et ajoutez les rôles séparément.

```sh
codex plugin marketplace add .
codex plugin add axiomworks@axiomworks-local
python installer/install.py install --only agents
```

Pour une installation individuelle, utilisez `$axiomworks` ou `$sdk-documentation-expert`. Avec l’extension, recherchez **AxiomWorks** dans le sélecteur ou saisissez `$axiomworks:axiomworks` ou `$axiomworks:sdk-documentation-expert`.

## Lancer une première tâche

Ouvrez une nouvelle tâche Codex. Précisez les chemins des fichiers, la version du produit, le public, les modifications autorisées et le résultat à vérifier. L’exemple utilise la compétence installée individuellement.

> $axiomworks Compare les deux versions dans examples/mica/request.md. Explique le facteur dix entre les premières mesures et donne une commande pour vérifier la correction.

[S1 · Reed](examples/reed/request.md) · [S2 · Mica](examples/mica/request.md) · [S3 · Orbit](examples/orbit/request.md)

## Valider et archiver

1. Demandez à A14 de suivre les étapes dans un environnement vierge. Pour chaque essai, consignez l’environnement, le résultat attendu, le résultat observé et la preuve correspondante.
2. A15 examine les conflits de versions et les questions en suspens. Après correction, relancez les exemples concernés et `python tools/aw.py verify`. L’exercice hors ligne utilise des données de démonstration. Documentez à part les essais sur le matériel réel.
3. Archivez les fichiers validés, leurs sources, le compte rendu des tests et la version. SiYuan est facultatif. La personne désignée active les accès, vérifie la destination et les droits, puis relit l’entrée enregistrée. Toute écriture ou publication requiert une autorisation.

## Mettre à jour, restaurer ou désinstaller

Consultez `status` avant toute modification. Pour mettre à jour, ouvrez le répertoire source de la version souhaitée, vérifiez `plan`, puis lancez `upgrade`. Utilisez `rollback` pour restaurer la version précédente ou `uninstall` pour désinstaller. Exécutez seulement la commande voulue.

- `python installer/install.py status`
- `python installer/install.py upgrade`
- `python installer/install.py rollback`
- `python installer/install.py uninstall`

Après chaque modification, contrôlez `status` et ouvrez une nouvelle tâche Codex. Pour mettre à jour l’extension, actualisez la source locale dans Codex et réinstallez-la. Pour la retirer, exécutez `codex plugin remove axiomworks@axiomworks-local`. Ajoutez `--only agents` pour gérer les rôles installés séparément.
