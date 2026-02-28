# DentScope Frontend

Interface web et mobile (Capacitor) pour la gestion de cabinet dentaire. Design épuré, composants réutilisables, responsive.

## Stack

- **React 19** + **TypeScript** + **Vite 7**
- **React Router** v7
- **Capacitor** (Android / iOS)
- Pas de lib UI : design system en CSS (tokens, composants maison)

## Démarrage

```bash
npm install
npm run dev
```

Ouvrir http://localhost:5173. L’API est proxifiée vers `http://localhost:8000` (voir `vite.config.ts`).

## Build

```bash
npm run build
```

Pour mobile (Capacitor) :

```bash
npm run build
npx cap sync
npx cap open android   # ou ios
```

## Structure

- `src/design-tokens.css` – variables CSS (couleurs, espacements, typo).
- `src/components/ui/` – Button, Input, Card, Spinner.
- `src/components/layout/` – AppLayout (sidebar desktop, bottom nav mobile), ProtectedRoute.
- `src/contexts/AuthContext.tsx` – auth (login, token, user).
- `src/services/api.ts` – client API (auth, patients, rendez-vous).
- `src/pages/` – Login, Dashboard, Patients (liste / détail / formulaire), Rendez-vous.

## Connexion

1. Démarrer le backend (voir `../backend/README.md`).
2. Si la base est vide : créer le premier admin via `POST /api/v1/auth/bootstrap` (ex. avec curl ou l’onglet « Bootstrap » dans les docs).
3. Se connecter avec email / mot de passe sur `/login`.

---

*Ce template utilise React + TypeScript + Vite. Voir la doc Vite pour aller plus loin.*
