# Audit de sécurité et d’optimisation – Backend DentScope

## Phase 1 – Rapport initial des problèmes classés par gravité

### Critique

| # | Problème | Fichier(s) | Impact | Scénario d’attaque |
|---|----------|------------|--------|---------------------|
| C1 | **SECRET_KEY par défaut en production** | `app/core/config.py` | Si `environment=production` sans `.env`, la clé reste `change-me-in-production-use-openssl-rand-hex-32`. Un attaquant peut forger des JWT et usurper n’importe quel utilisateur. | Déploiement en prod sans définir `SECRET_KEY` → forgery de tokens admin. |
| C2 | **Absence de validation de la force de SECRET_KEY** | `app/core/config.py` | Même avec `.env`, une clé courte ou prévisible (ex. "secret") permet le brute-force des signatures JWT. | Clé faible → attaque par dictionnaire sur la signature. |

### Élevé

| # | Problème | Fichier(s) | Impact | Correction recommandée |
|---|----------|------------|--------|--------------------------|
| E1 | **Bootstrap sans garde-fou en production** | `app/api/v1/routes/auth.py` | `POST /auth/bootstrap` reste accessible même après création du premier admin. En prod, un attaquant pourrait créer un second admin si la vérification “aucun utilisateur” venait à être contournée ou réinitialisée. | Exiger une variable d’environnement (ex. `BOOTSTRAP_ENABLED=true`) et/ou désactiver si `environment=production`. |
| E2 | **Pas de rate limiting sur login / bootstrap** | `main.py`, routes auth | Brute-force sur les mots de passe (malgré verrouillage après N échecs, la pression peut être répartie sur IP). Bootstrap peut être spammé. | Middleware ou dépendance de rate limiting (ex. slowapi) sur `/auth/login` et `/auth/bootstrap`. |
| E3 | **Filtre `table_concernée` non restreint** | `app/services/audit_read_service.py`, `app/api/v1/routes/admin.py` | Le paramètre de requête `table` est envoyé tel quel en filtre. Si d’autres parties du code s’appuient sur cette valeur, injection ou énumération de tables. Actuellement utilisé en égalité SQLAlchemy, mais pas de liste blanche. | Liste blanche des noms de tables autorisés pour l’audit. |
| E4 | **Absence de headers de sécurité HTTP** | `main.py` | Pas de X-Content-Type-Options, X-Frame-Options, etc. Exposition aux attaques par le navigateur (clickjacking, MIME sniffing). | Middleware ajoutant les en-têtes de sécurité (voir plan de correction). |

### Moyen

| # | Problème | Fichier(s) | Impact | Correction |
|---|----------|------------|--------|------------|
| M1 | **Mode paiement libre (chaîne)** | `app/schemas/paiement.py` | L’API accepte toute chaîne pour `mode`. Données incohérentes, reporting faussé, éventuels problèmes métier. | Utiliser `ModePaiementEnum` dans `PaiementCreate` (validation stricte). |
| M2 | **UserResponse en Pydantic v1** | `app/schemas/auth.py` | `class Config: from_attributes = True` est la syntaxe v1. En Pydantic v2, utiliser `model_config = ConfigDict(from_attributes=True)`. | Migrer vers `model_config` pour cohérence et évolution. |
| M3 | **Message d’erreur détaillé après token invalide** | `app/core/dependencies.py` | “Utilisateur introuvable” après décodage du token peut indiquer que l’id existe en base (fuite d’info). | Message générique : “Token invalide ou expiré” pour tous les cas 401 après lecture du token. |
| M4 | **CORS avec allow_credentials=True** | `main.py` | Si `cors_origins` contenait `*` en prod, les credentials ne seraient pas autorisés par le navigateur ; risque si la config est modifiée. | Documenter et, si possible, valider en prod que `*` n’est pas utilisé quand `allow_credentials=True`. |
| M5 | **Pas de .env.example** | Racine backend | Variables attendues non documentées → mauvaises configs en déploiement. | Ajouter `.env.example` avec toutes les variables et commentaires. |

### Faible

| # | Problème | Fichier(s) | Impact | Correction |
|---|----------|------------|--------|------------|
| F1 | **Pagination `limit` max 200** | `app/schemas/common.py` | Déjà limité à 200, mais un `skip` très grand peut surcharger la base. | Conserver la limite ; éventuellement plafonner `skip` ou refuser au-delà d’un seuil (ex. 10_000). |
| F2 | **Debug et echo SQL** | `app/core/config.py`, `app/core/database.py` | `echo=settings.debug` peut exposer des requêtes en logs. | S’assurer que `debug=False` en production (déjà le défaut). |
| F3 | **Dépendances non épinglées** | `requirements.txt` | Versions en `>=` sans plafond : une mise à jour peut introduire des régressions ou CVE. | Documenter la politique (pinning en prod recommandé). |

---

## Phase 2 – Plan de correction priorisé

1. **Config et secrets** : Validation de `SECRET_KEY` en production ; `.env.example`.
2. **Headers de sécurité** : Middleware dans `main.py`.
3. **Bootstrap** : Garde-fou selon `ENVIRONMENT` et/ou `BOOTSTRAP_ENABLED`.
4. **Rate limiting** : slowapi sur les routes sensibles (login, bootstrap).
5. **Audit** : Liste blanche pour `table_concernée`.
6. **Schémas** : `ModePaiementEnum` dans `PaiementCreate` ; `UserResponse` en Pydantic v2.
7. **Dépendances** : Message 401 générique dans `get_current_user`.
8. **Documentation** : Mise à jour README si nécessaire.

---

## Phase 3 – Application des modifications (résumé)

| Fichier | Modification |
|---------|--------------|
| `app/core/config.py` | `model_validator` exigeant SECRET_KEY en production (min. 32 car., ≠ défaut). Ajout `bootstrap_enabled`. |
| `.env.example` | Création avec toutes les variables documentées. |
| `main.py` | Middleware `SecurityHeadersMiddleware` (X-Content-Type-Options, X-Frame-Options, X-XSS-Protection, Referrer-Policy). Intégration slowapi (limiter + exception handler). |
| `app/core/rate_limit.py` | Nouveau module : instance `Limiter(key_func=get_remote_address)`. |
| `app/api/v1/routes/auth.py` | Rate limit 5/min sur login, 3/min sur bootstrap. Garde-fou bootstrap : `bootstrap_enabled` et en prod si utilisateurs existants → 403. |
| `app/services/audit_read_service.py` | Liste blanche `ALLOWED_AUDIT_TABLES` ; filtre `table_concernée` appliqué seulement si dans la liste. |
| `app/schemas/paiement.py` | `PaiementCreate.mode` typé en `ModePaiementEnum`. |
| `app/schemas/auth.py` | `UserResponse` : `model_config = ConfigDict(from_attributes=True)` (Pydantic v2). |
| `app/services/paiement_service.py` | `create_paiement` : persistance de `data.mode.value` (enum → string). |
| `app/core/dependencies.py` | Message 401 générique « Token invalide ou expiré » lorsque l’utilisateur est introuvable après décodage du token. |
| `requirements.txt` | Ajout `slowapi>=0.1.9`. |

---

## Phase 4 – Validation finale et résumé avant/après

- **Critique** : SECRET_KEY obligatoire et forte en production (validation au chargement).
- **Élevé** : Bootstrap protégé par `bootstrap_enabled` et en production par vérification du nombre d’utilisateurs. Rate limiting sur login (5/min) et bootstrap (3/min). Filtre audit `table_concernée` limité à une liste blanche. Headers de sécurité ajoutés.
- **Moyen** : Mode paiement validé par enum. UserResponse en Pydantic v2. Message 401 uniformisé. .env.example ajouté.

| Risque | Avant | Après |
|--------|--------|--------|
| Forgery JWT en production | Possible si SECRET_KEY par défaut | Refusé au démarrage |
| Abus login / bootstrap | Pas de limite par IP | 5/min et 3/min par IP |
| Bootstrap après premier admin (prod) | Accessible | 403 si utilisateurs existent |
| Filtre audit (table) | Toute chaîne | Liste blanche |
| Headers navigateur | Absents | X-Content-Type-Options, X-Frame-Options, etc. |
| Mode paiement | Chaîne libre | Enum stricte |
| Fuite d’info 401 | « Utilisateur introuvable » | « Token invalide ou expiré » |

---

## Références

- OWASP Top 10 (2021+) : A02:2021 Cryptographic Failures, A07:2021 Identification and Authentication Failures.
- OWASP API Security : rate limiting, validation des entrées, sécurisation des tokens.
- Headers : OWASP Secure Headers Project, MDN.
