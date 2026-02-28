# Vision produit DentScope SaaS

Document de synthèse pour la communication interne ou les parties prenantes (investisseurs, partenaires). Détails complets : [INVENTAIRE-CONCURRENTS-ET-VISION-SAAS.md](INVENTAIRE-CONCURRENTS-ET-VISION-SAAS.md).

---

## Principes

- **Une plateforme** : réunir dans DentScope les capacités des logiciels du marché (agenda, patients, actes, devis, paiements, tiers payant, télétransmission, rappels, portail patient, imagerie) tout en gardant une seule cohérence produit.
- **Identité** : spécialisation **dentaire**, conformité **française** (RGPD, NSS, RPPS, nomenclature, M14), modèle cabinet(s) avec rôles (admin, praticien, assistante, secrétaire, coordinateur).
- **Au-delà** : expérience moderne (React, mobile), API ouverte, indicateurs avancés, offline-first et sync, extensibilité (modules optionnels).

---

## Architecture cible

- **Clients** : Web App, Mobile (Capacitor), Portail patient.
- **SaaS** : API FastAPI, Auth/SSO, multi-tenant (organisation → cabinets → utilisateurs), sync offline/online.
- **Données** : PostgreSQL par tenant, stockage documents/radios, file d’attente rappels/emails.

---

## Roadmap en 5 phases

| Phase | Contenu |
|-------|--------|
| **1 – Cœur renforcé** | Télétransmission / tiers payant ; rappels et confirmations automatisés (SMS/email) ; signature électronique ; rapprochement bancaire. |
| **2 – Portail patient** | Portail patient (RDV, annulation, pré-accueil) ; sync agenda ; option téléconsultation intégrée. |
| **3 – Clinique** | Schéma dentaire ; imagerie (stockage, visualisation, liaison actes/dossiers) ; anamnèse et formulaires pré-accueil structurés. |
| **4 – SaaS** | Multi-tenant ; inscription/onboarding en ligne ; abonnements (Stripe) ; hébergement cloud, sauvegardes, SLA. |
| **5 – Au-delà** | Offline-first et sync bidirectionnelle ; APIs publiques (webhooks, compta, labos) ; indicateurs avancés ; option IA (codification, rappels, résumé dossier). |

---

## Différenciation

- **Un seul produit** : tout le flux (RDV, dossier, actes, devis, paiements, tiers payant, rappels, portail) dans DentScope, sans cumul Doctolib + autre outil.
- **Dentaire et français** : nomenclature, RPPS, NSS, mutuelles, M14, RGPD, export dossier, télétransmission française.
- **Technique** : une API, frontend unifié (web + mobile), offline et sync, API ouverte et extensibilité.
