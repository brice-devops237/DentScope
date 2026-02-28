# Inventaire des logiciels, positionnement DentScope et vision SaaS

## 1. Inventaire des fonctionnalités par logiciel

### 1.1 DentalSoft / logiciels dentaires « tout-en-un » (FR/BE)

| Domaine | Fonctionnalités |
|--------|------------------|
| **Patients** | Dossier complet, historique consultations, signature électronique, documents signés |
| **Agenda** | Jour/semaine/mois, disponibilités, rappels automatiques SMS/email |
| **Facturation** | Honoraires automatiques, tiers payant, journal des recettes, rapprochement bancaire |
| **Clinique** | Schéma dentaire graphique, imagerie (Vatech, Sirona, Planmeca), laboratoires prothèses, module orthodontie |
| **Stocks** | Gestion des stocks (option) |
| **Accès** | Cloud, accès distant (PC, tablette, smartphone) |
| **Télétransmission** | eHealth / MyCareNet, télétransmission |
| **Autres** | Ordonnances + base Vidal, prise de RDV en ligne, statistiques, traçabilité des actes |

**Positionnement DentScope** : DentScope couvre déjà patients, agenda, actes, devis, paiements, cabinets/fauteuils, praticiens, plans de traitement, documents, rappels, protocoles, indicateurs (CA, occupation, impayés), audit et export RGPD. Il manque : schéma dentaire, imagerie, tiers payant/télétransmission, rappels SMS/email automatisés, signature électronique, intégration Vidal, prise de RDV en ligne côté patient.

---

### 1.2 Open Dental

| Domaine | Fonctionnalités |
|--------|------------------|
| **Modules** | Appointments, Family (patients/famille), Account (facturation), Treatment Plan, Chart (clinique), Imaging, Manage (admin) |
| **Finance** | Billing/Finance Charges, Late Charges, Repeating Charges |
| **Multi-sites** | Clinics (multi-lieux), Enterprise Setup |
| **Assurance** | Capitation, Medicaid, Medical Insurance, devis assurance dans le plan de traitement |
| **eServices** | eClipboard, Patient Portal, Web Forms, eReminders/eConfirmations/Arrivals, SMS, email sécurisé, ODMobile, Web Sched (recall, ASAP, nouveaux/existants) |
| **Spécial** | Dental schools, EHR, hôpitaux, dépistages santé publique |

**Positionnement DentScope** : Même cœur (RDV, patients, comptes, plans de traitement, clinique, admin). DentScope a déjà multi-cabinets/fauteuils, indicateurs, audit, export RGPD ; Open Dental a un portail patient, rappels/confirmations automatisés, Web Sched, et un écosystème US (assurance, Medicaid). DentScope se positionne en « stack moderne + conformité française » ; à ajouter : portail patient, rappels/confirmations automatisés, prise de RDV en ligne.

---

### 1.3 Doctolib (côté cabinet)

| Domaine | Fonctionnalités |
|--------|------------------|
| **RDV** | Agenda en ligne, prise de RDV par les patients, rappels SMS/email pour réduire absences |
| **Administratif** | Facturation, télétransmission, agrément SESAM-Vitale, documents (réception/classement), statistiques, paiements, activité |
| **Patient** | Pré-accueil en ligne, ordonnances et documents sécurisés, mise à jour des infos par le patient (domicile ou salle d’attente) |
| **Clinique** | Aide à la prescription (partenariat VIDAL) |
| **Autres** | Téléconsultation intégrée, application mobile, gain de temps administratif |

**Positionnement DentScope** : Doctolib est d’abord une plateforme de **visibilité et prise de RDV** + téléconsultation + outils cabinet. DentScope est un **logiciel de gestion interne** (dossiers, actes, devis, paiements, indicateurs). Complémentaire : DentScope = back-office ; Doctolib = visibilité + RDV en ligne. Pour un SaaS DentScope « complet », il faudra : prise de RDV en ligne (portail patient), rappels/confirmations, option téléconsultation, et à terme intégration ou remplacement partiel (sync agenda, télétransmission).

---

### 1.4 Logiciels dentaires français (Veasy, Giantix, Denteo, CGM DentAdmin…)

| Domaine | Fonctionnalités communes |
|--------|---------------------------|
| **Tiers payant / facturation** | Tiers payant numérique (eFact), télétransmission, eHealth, rapprochement bancaire |
| **Patients** | Dossier avec historique, traitements, radios, signature électronique, anamnèse numérique |
| **Agenda** | Agenda en ligne, prise de RDV en ligne |
| **Clinique** | Dossier clinique, radios, plans de traitement et devis numériques |
| **Stocks** | Gestion des stocks liée aux dossiers (Giantix) |
| **Technique** | Cloud, TPE connecté (Giantix), IA pour assistance administrative (Giantix) |
| **Conformité** | RGPD |

**Positionnement DentScope** : DentScope a déjà dossiers, RDV, actes, devis, paiements, plans de traitement, documents, indicateurs, audit, export RGPD. Il manque : **télétransmission / tiers payant**, signature électronique, anamnèse structurée, imagerie/radios, prise de RDV en ligne, rappels automatisés (SMS/email), rapprochement bancaire, option stocks, IA (assistance).

---

### 1.5 GNU Health

| Domaine | Fonctionnalités |
|--------|------------------|
| **Santé** | Patients, centres, maladies, RDV, vaccinations, médicaments |
| **Spécialités** | Pédiatrie (néonato, psychosocial), gynéco (obstétrique, post-partum), laboratoire, chirurgie (checklists, historique), ICU |
| **Patient** | Hospitalisation, lits, plans de soins |
| **Stocks** | Pharmacie, mouvements automatisés |
| **Facturation** | Intégration administrative/financière |
| **Calendrier** | RDV et hospitalisations |
| **Autres** | Génétique, style de vie, facteurs socio-économiques, historique médical, Tryton (compta, stocks, achats) |

**Positionnement DentScope** : GNU Health cible hôpitaux et santé globale. DentScope cible le **cabinet dentaire**. DentScope n’a pas à reprendre l’hospitalier ni les spécialités médicales ; il peut s’inspirer des idées : plans de soins structurés, intégration compta/stocks si besoin, calendrier unifié. Pas d’alignement fonctionnel direct ; positionnement = « spécialisé dentaire » vs « santé généraliste/hospitalier ».

---

### 1.6 Odoo (modules santé)

| Domaine | Fonctionnalités |
|--------|------------------|
| **ERP** | CRM, comptabilité, RH, achats, ventes, inventaire |
| **Santé** | Modules santé (RDV, patients, facturation santé) intégrés au reste de l’ERP |

**Positionnement DentScope** : Odoo = horizontal (tous secteurs). DentScope = **vertical dentaire**. Le SaaS DentScope doit rester centré dentaire ; on peut prévoir des **intégrations** (export compta, facturation) plutôt que de devenir un ERP. Idée : « meilleur du dentaire + APIs pour compta/CRM externes ».

---

### 1.7 Qare, Mondocteur, Keldoc (plateformes RDV / téléconsultation)

| Domaine | Fonctionnalités |
|--------|------------------|
| **RDV** | Prise de RDV en ligne, rappels, annulations |
| **Téléconsultation** | Visio sécurisée, prescription, suivi |
| **Côté cabinet** | Agenda, statistiques de consultation, facturation téléconsultation |

**Positionnement DentScope** : Ces acteurs sont des **place de marché** (mise en relation patient–praticien). DentScope = outil **interne** du cabinet. En SaaS, DentScope peut proposer sa propre **prise de RDV en ligne** et une **téléconsultation intégrée** pour garder la cohérence des dossiers et éviter la dispersion des données.

---

## 2. Synthèse des écarts DentScope aujourd’hui

| Catégorie | Présent dans DentScope | Manquant ou à renforcer |
|-----------|------------------------|--------------------------|
| **Patients** | Dossier, timestamps, audit, export RGPD | Signature électronique, anamnèse structurée, formulaire pré-accueil |
| **Agenda / RDV** | CRUD, annulation, lien patient/praticien/fauteuil | Prise de RDV en ligne (portail patient), rappels/confirmations automatisés (SMS/email) |
| **Facturation** | Devis, paiements, modes, contre-passation | Tiers payant, télétransmission (SESAM-Vitale, eHealth), rapprochement bancaire |
| **Clinique** | Actes, plans de traitement, documents | Schéma dentaire, imagerie/radios, intégration laboratoires |
| **Communication** | Rappels (entités) | Envoi effectif SMS/email, confirmations, rappels automatiques |
| **Accès** | Web, mobile (Capacitor) | Portail patient, téléconsultation |
| **Conformité** | RGPD export, audit | Signature électronique, agréments (SESAM-Vitale si facturation sécu) |
| **Multi-structure** | Cabinets, fauteuils, praticiens | Multi-tenant SaaS (organisation/cabinet), facturation par structure |

---

## 3. Vision : DentScope en SaaS unifiant les fonctionnalités et allant au-delà

### 3.1 Principes

- **Réunir** les capacités des logiciels listés (agenda, patients, actes, devis, paiements, tiers payant, télétransmission, rappels, portail patient, imagerie, etc.) dans une **seule plateforme cohérente**.
- **Garder l’identité** : spécialisation **dentaire**, conformité **française** (RGPD, NSS, RPPS, nomenclature, M14), modèle **cabinet(s)** avec rôles (admin, praticien, assistante, secrétaire, coordinateur).
- **Viser plus loin** : expérience utilisateur moderne (React, mobile), API ouverte, indicateurs avancés, offline-first puis sync, extensibilité (plugins ou modules optionnels).

### 3.2 Architecture cible (SaaS)

```mermaid
flowchart TB
  subgraph clients [Clients]
    Web[Web App]
    Mobile[Mobile Capacitor]
    Patient[Portail Patient]
  end
  subgraph saas [DentScope SaaS]
    API[API FastAPI]
    Auth[Auth / SSO]
    MultiTenant[Multi-tenant Orgs/Cabinets]
    Sync[Sync offline/online]
  end
  subgraph data [Données]
    PG[(PostgreSQL tenant)]
    Blob[Stockage documents/radios]
    Queue[File d'attente rappels/emails]
  end
  Web --> API
  Mobile --> API
  Patient --> API
  API --> Auth
  API --> MultiTenant
  API --> Sync
  API --> PG
  API --> Blob
  API --> Queue
```

- **Multi-tenant** : organisation (société) → cabinets → utilisateurs ; isolement des données par organisation.
- **Portail patient** : prise de RDV, consultation des prochains RDV, formulaire pré-accueil, documents/ordonnances sécurisés (option).
- **Sync offline** : frontend (PWA/Capacitor) avec base locale (IndexedDB/SQLite), file de commandes ; au retour en ligne, synchronisation bidirectionnelle avec l’API (conflits gérés par stratégie définie).

### 3.3 Roadmap fonctionnelle (ordre logique)

- **Phase 1 – Cœur renforcé**
  - Télétransmission / tiers payant (eHealth, SESAM-Vitale selon réglementation).
  - Rappels et confirmations automatisés (SMS/email) avec file de jobs.
  - Signature électronique (documents / consentements).
  - Rapprochement bancaire (import relevés, rapprochement des paiements).

- **Phase 2 – Portail patient et RDV en ligne**
  - Portail patient (authentification, prise de RDV, annulation, pré-accueil).
  - Synchronisation agenda cabinet ↔ portail.
  - Option téléconsultation intégrée (visio + trace dans le dossier).

- **Phase 3 – Clinique et données**
  - Schéma dentaire (visualisation et saisie par dent/face).
  - Imagerie : stockage, visualisation, liaison avec actes/dossiers (et à terme intégration appareils si besoin).
  - Anamnèse et formulaires pré-accueil structurés (templates, champs personnalisables).

- **Phase 4 – SaaS et multi-structure**
  - Modèle multi-tenant (organisation, cabinets, facturation par org ou par cabinet).
  - Inscription / onboarding en ligne, gestion des abonnements (Stripe ou équivalent).
  - Hébergement cloud, sauvegardes, SLA.

- **Phase 5 – Au-delà**
  - Mode offline-first : file de commandes côté client, sync bidirectionnelle, résolution de conflits.
  - APIs publiques documentées (webhooks, intégrations compta, labos).
  - Tableaux de bord et indicateurs avancés (prédictifs, comparaisons périodes, objectifs).
  - Option IA : aide à la codification, suggestions de rappels, résumé de dossier (dans le cadre éthique et RGPD).

### 3.4 Cohérence et différenciation

- **Un seul produit** : pas de « Doctolib + un autre outil » ; tout le flux (RDV, dossier, actes, devis, paiements, tiers payant, rappels, portail) dans DentScope.
- **Dentaire et français** : nomenclature, RPPS, NSS, mutuelles, M14, RGPD, export dossier, télétransmission française.
- **Technique** : une API unique, une base de données par tenant (ou schéma par tenant), frontend unifié (web + mobile Capacitor), possibilité d’offline et de sync.
- **Plus loin** : API ouverte, indicateurs avancés, offline-first, extensibilité (modules optionnels ou partenaires).
