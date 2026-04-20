# Cahier des charges MVP — Plateforme de gestion de cheptel en Algérie

## 1) Vision & périmètre

### Objectif produit
Créer une plateforme multi-canaux pour la gestion du cheptel algérien :
- **Application Android** pour les éleveurs et agents agréés,
- **Interface Web** pour les utilisateurs métier,
- **Dashboard d’administration** pour le suivi statistique et les décisions sanitaires.

### Espèces couvertes
- Ovin
- Bovin
- Caprin
- Camelin

### Langues prises en charge
- Arabe
- Français
- Anglais

### Parties prenantes
- Éleveur
- Agent agréé
- Vétérinaire
- Administration

### MVP (version 1)
1. Authentification et gestion des rôles.
2. Création et suivi des fiches animaux.
3. Déclaration de naissance et décès (avec validation vétérinaire).
4. Suivi santé: vaccination, contrôle vétérinaire, alertes de rappel.
5. Transactions achat/vente via Android (éleveur ou agent agréé).
6. Dashboard administration (achats, ventes, naissances, décès, alertes).
7. Blocage administratif des transactions en cas de maladie/pandémie.

---

## 2) Spécifications fonctionnelles (cas d’usage)

### UC-01 — Ajouter un animal
- **Acteur**: Éleveur / Agent agréé
- **Précondition**: Compte actif, élevage enregistré
- **Étapes**:
  1. Ouvrir “Nouveau animal”.
  2. Saisir espèce, race, sexe, date de naissance, identifiant boucle.
  3. Valider l’enregistrement.
- **Résultat**: Animal créé avec statut “Actif”.

### UC-02 — Déclarer une naissance
- **Acteur**: Éleveur / Agent agréé, puis Vétérinaire
- **Étapes**:
  1. Déclarer la naissance (mère, date, espèce, nombre).
  2. Le vétérinaire confirme la déclaration.
- **Résultat**: Naissance validée et visible dans les statistiques.

### UC-03 — Déclarer un décès
- **Acteur**: Éleveur / Agent agréé, puis Vétérinaire
- **Étapes**:
  1. Déclarer le décès (animal, date, motif).
  2. Le vétérinaire intervient et confirme.
- **Résultat**: Animal passe au statut “Décédé”, événement historisé.

### UC-04 — Enregistrer une vaccination
- **Acteur**: Vétérinaire
- **Étapes**:
  1. Rechercher l’animal.
  2. Ajouter vaccin, lot, date, prochain rappel.
- **Résultat**: Historique santé mis à jour + alerte future programmée.

### UC-05 — Enregistrer un contrôle vétérinaire
- **Acteur**: Vétérinaire
- **Étapes**:
  1. Créer une visite de contrôle.
  2. Saisir observations et recommandation.
- **Résultat**: Rapport de contrôle lié à l’animal/l’élevage.

### UC-06 — Achat/Vente d’animaux
- **Acteur**: Éleveur ou Agent agréé
- **Étapes**:
  1. Initier une transaction (achat/vente).
  2. Sélectionner animaux et parties.
  3. Soumettre pour vérification de conformité.
- **Règle**: Refus automatique si statut sanitaire bloquant.
- **Résultat**: Transaction approuvée/rejetée avec motif.

### UC-07 — Blocage administratif sanitaire
- **Acteur**: Administration
- **Étapes**:
  1. Déclarer un niveau d’alerte sanitaire (maladie/pandémie).
  2. Appliquer blocage géographique ou par éleveur.
- **Résultat**: Blocage des achats/ventes concernées.

### UC-08 — Tableau de bord administration
- **Acteur**: Administration
- **Indicateurs**:
  - Volume achat/vente
  - Naissances/décès
  - Taux de vaccination
  - Alertes et zones à risque
- **Résultat**: Pilotage en temps réel et exports.

---

## 3) Données métier à définir

### Entité Animal
- id_animal
- identifiant_boucle
- espèce (ovin/bovin/caprin/camelin)
- race
- sexe
- date_naissance
- mère_id / père_id
- statut (actif, vendu, décédé)
- élevage_id

### Entité Santé
- id_evenement_sante
- type (vaccination, contrôle, maladie)
- date_evenement
- vétérinaire_id
- médicament/vaccin
- date_prochain_rappel
- remarques

### Entité Reproduction
- id_repro
- animal_mère_id
- date_saillie
- date_diagnostic
- date_mise_bas
- résultat

### Entité Transaction
- id_transaction
- type (achat/vente)
- vendeur_id
- acheteur_id
- initiateur (éleveur/agent)
- date_transaction
- montant
- statut_validation
- motif_rejet

### Entité Alerte Sanitaire
- id_alerte
- type_alerte (maladie/pandémie)
- niveau
- zone (wilaya/commune)
- date_début / date_fin
- action (surveillance, blocage)

---

## 4) Contraintes terrain (Algérie)

- Mode **offline-first** sur Android + synchronisation différée.
- Compatibilité smartphones Android d’entrée/milieu de gamme.
- Multi-langue: arabe/français/anglais.
- Gestion locale des formats (DZD, dates, téléphone).
- Journal d’audit obligatoire sur événements critiques.

---

## 5) Architecture technique recommandée

- **Android**: Kotlin natif (ou Flutter si une base multi-plateforme est visée).
- **Web + Dashboard**: React + composant dataviz.
- **Backend API**: NestJS (Node.js) ou FastAPI.
- **Base de données**: PostgreSQL.
- **Auth**: JWT + RBAC (rôles et permissions fines).
- **Files/exports**: stockage objet compatible S3.
- **Notifications**: Push + SMS pour alertes vaccination/sanitaire.

---

## 6) UX/UI à préparer

### Écrans Android
1. Connexion / choix langue
2. Liste cheptel
3. Fiche animal
4. Déclaration naissance/décès
5. Achat/Vente
6. Calendrier vaccinal

### Écrans Web / Dashboard
1. Vue synthèse nationale/régionale
2. Statistiques achats/ventes
3. Naissances/décès
4. Couverture vaccinale
5. Alertes maladies/pandémies
6. Gestion blocages administratifs

---

## 7) Sécurité, conformité, exploitation

- Chiffrement des données sensibles (au repos et en transit).
- Sauvegardes automatiques et plan de restauration.
- Journalisation complète: qui, quoi, quand.
- Validation vétérinaire pour naissance, décès, vaccination, contrôle.
- Blocage transactionnel selon règles sanitaires administratives.

---

## 8) Planning & budget (proposition)

### Chronologie MVP (12 semaines)
- S1-S2: cadrage détaillé + maquettes
- S3-S4: modèle données + API socle
- S5-S7: app Android (flux clés)
- S8-S9: dashboard admin + statistiques
- S10: workflow sanitaire/blocage
- S11: tests intégrés
- S12: pilote terrain

### Équipe minimale
- 1 Product Owner
- 1 Dev Android
- 1 Dev Web
- 1 Dev Backend
- 1 QA
- 1 UX/UI (part-time)

---

## 9) Livrables de démarrage (checklist)

- [ ] Vision produit (2 pages)
- [ ] Rôles & permissions
- [ ] Backlog MVP priorisé
- [ ] 10 à 15 cas d’usage détaillés
- [ ] Dictionnaire de données
- [ ] Maquettes écrans clés
- [ ] Architecture cible
- [ ] Plan de tests
- [ ] Planning + budget

---

## Décisions spécifiques déjà validées (votre besoin)

- Langues: **arabe + français + anglais**.
- Espèces: **ovin, bovin, caprin, camelin**.
- L’éleveur peut faire achat/vente **directement** ou via **agent agréé**.
- Le vétérinaire intervient sur **naissance, décès, vaccination, contrôle**.
- L’administration utilise le dashboard pour le suivi statistique et les alertes.
- En cas de maladie/pandémie: **blocage des achats/ventes** ciblé.
