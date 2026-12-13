---
source: procedure_triage_sinistres_auto.docx
sha256: 60ddf279673b7daa1ee6f6b3ea7730ed0c4274f6bd5a7b001082c8e1c2b338e0
converter: markitdown
converted: 2026-12-13
chars: 2660
---

Procédure de pré-analyse (triage) des sinistres automobiles

Référence PRO-SIN-AUTO-004 - version 3.2 - Direction Indemnisation - Atlas Assurances (fictif).

# 1. Objet

Cette procédure décrit la pré-analyse d'un sinistre automobile déclaré, avant toute décision d'indemnisation. Le gestionnaire reste seul décisionnaire de la prise en charge.

# 2. Délais

La pré-analyse doit être réalisée sous 48 heures ouvrées après la déclaration. Un sinistre non pré-analysé après 5 jours ouvrés est signalé au responsable d'équipe.

# 3. Vérification des garanties

* Formule TIERS : seule la responsabilité civile est couverte. Les dommages au véhicule de l'assuré ne sont pas pris en charge, sauf option BRIS\_DE\_GLACE pour les vitrages.
* Formule TIERS\_PLUS : couvre en plus le bris de glace, le vol, l'incendie et les catastrophes naturelles.
* Formule TOUS\_RISQUES : couvre l'ensemble des dommages au véhicule, y compris collision et stationnement.
* La franchise contractuelle s'applique, sauf pour le bris de glace lorsque l'option BRIS\_DE\_GLACE est souscrite.
* Une police au statut RESILIEE à la date de survenance n'ouvre droit à aucune garantie.

# 4. Signaux de fraude

Le score de fraude est calculé par l'entrepôt de données (tableau de bord BI). Les signaux sont : sinistre survenu moins de 30 jours après la date d'effet, au moins deux autres sinistres sur 12 mois, déclaration tardive (plus de 30 jours), montant estimé supérieur au 90e centile du type de sinistre.

Si le score est supérieur ou égal à 50, le dossier est transmis à la cellule anti-fraude avant toute autre action. Le gestionnaire ne contacte pas l'assuré au sujet de la suspicion.

# 5. Expertise

Une expertise est obligatoire si le montant estimé dépasse 3 000 EUR, ou pour tout sinistre de type VOL ou INCENDIE. En dessous, le devis d'un garage agréé suffit.

# 6. Contenu de la note de pré-analyse

* Résumé du sinistre (date, type, circonstances, montant estimé).
* Vérification des garanties et franchise applicable.
* Historique et signaux de fraude, avec le score.
* Fourchette de coût attendue (référentiel de réparation par type et ville).
* Prochaine étape recommandée : expertise, devis garage agréé, cellule anti-fraude, ou demande de pièces.
* Sources consultées (numéros de sinistre, police, documents).

# 7. Données personnelles

Les coordonnées bancaires (IBAN) ne doivent jamais figurer dans une note de pré-analyse. Seules les données nécessaires à l'analyse sont utilisées (minimisation RGPD).

|  |  |  |
| --- | --- | --- |
| Formule | Franchise (EUR) | Bris de glace |
| TIERS | 0 | Option |
| TIERS\_PLUS | 300 | Inclus |
| TOUS\_RISQUES | 450 | Inclus |
