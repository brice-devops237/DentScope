/**
 * Client API DentScope – tous les modules.
 * Base URL : /api/v1 (proxy Vite vers backend).
 * Sur 401 : tente un refresh token puis relance la requête ; déconnexion si le refresh échoue.
 */

const API_BASE = import.meta.env.VITE_API_URL ?? "/api/v1";

export interface ApiError {
  detail: string;
  status: number;
}

export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface AuthCallbacks {
  getToken: () => string | null;
  getRefreshToken: () => string | null;
  setTokens: (access: string, refresh: string) => void;
  onSessionExpired: () => void;
}

let authCallbacks: AuthCallbacks | null = null;

export function setApiAuthCallbacks(callbacks: AuthCallbacks | null) {
  authCallbacks = callbacks;
}

/** Requête sans retry 401 (utilisée pour /auth/refresh et /auth/login). */
async function requestNoRetry<T>(
  path: string,
  options: RequestInit & { token?: string } = {}
): Promise<T> {
  const { token, ...init } = options;
  const url = path.startsWith("http") ? path : `${API_BASE}${path}`;
  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...(init.headers as Record<string, string>),
  };
  if (token) {
    (headers as Record<string, string>)["Authorization"] = `Bearer ${token}`;
  }
  const res = await fetch(url, { ...init, headers });
  const text = await res.text();
  let data: unknown = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch {
      // pas JSON
    }
  }
  if (!res.ok) {
    const detail =
      typeof data === "object" && data !== null && "detail" in data
        ? String((data as { detail: unknown }).detail)
        : res.statusText || "Erreur";
    throw { detail, status: res.status } as ApiError;
  }
  return data as T;
}

async function request<T>(
  path: string,
  options: RequestInit & { token?: string; _isRetry?: boolean } = {}
): Promise<T> {
  const { token, _isRetry, ...init } = options;
  const run = async (accessToken: string | undefined): Promise<T> => {
    return requestNoRetry<T>(path, { ...init, token: accessToken });
  };

  let accessToken = token ?? undefined;
  const isAuthRoute = path === "/auth/login" || path === "/auth/refresh" || path === "/auth/bootstrap";
  if (!accessToken && authCallbacks && !_isRetry && !isAuthRoute) {
    accessToken = authCallbacks.getToken() ?? undefined;
  }

  try {
    return await run(accessToken);
  } catch (err) {
    const apiErr = err as ApiError;
    const shouldRetry =
      apiErr?.status === 401 && !_isRetry && authCallbacks && accessToken != null;
    if (!shouldRetry) throw err;

    const refreshToken = authCallbacks.getRefreshToken();
    if (!refreshToken) {
      authCallbacks.onSessionExpired();
      throw err;
    }

    try {
      const pair = await requestNoRetry<TokenPair>("/auth/refresh", {
        method: "POST",
        body: JSON.stringify({ refresh_token: refreshToken }),
      });
      authCallbacks.setTokens(pair.access_token, pair.refresh_token);
      return await run(pair.access_token);
    } catch {
      authCallbacks.onSessionExpired();
      throw err;
    }
  }
}

export const api = {
  get: <T>(path: string, token?: string) => request<T>(path, { method: "GET", token }),
  post: <T>(path: string, body: unknown, token?: string) =>
    request<T>(path, { method: "POST", body: JSON.stringify(body), token }),
  patch: <T>(path: string, body: unknown, token?: string) =>
    request<T>(path, { method: "PATCH", body: JSON.stringify(body), token }),
  delete: <T>(path: string, token?: string) => request<T>(path, { method: "DELETE", token }),
};

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  skip: number;
  limit: number;
}

// —— Auth ——
export interface UserResponse {
  id: number;
  email: string;
  nom: string;
  prenom: string;
  role: string;
  actif: boolean;
}

export const authApi = {
  login: (email: string, password: string) =>
    api.post<TokenPair>("/auth/login", { email, password }),
  bootstrap: (data: { email: string; password: string; nom: string; prenom: string }) =>
    api.post<TokenPair>("/auth/bootstrap", data),
  refresh: (refresh_token: string) =>
    api.post<TokenPair>("/auth/refresh", { refresh_token }),
  me: (token: string) => api.get<UserResponse>("/auth/me", token),
};

// —— Patients ——
export interface Patient {
  id: number;
  nom: string;
  prenom: string;
  civilite?: string | null;
  date_naissance?: string | null;
  sexe?: string | null;
  telephone?: string | null;
  email?: string | null;
  adresse?: string | null;
  code_postal?: string | null;
  ville?: string | null;
  actif: boolean;
  created_at: string;
  updated_at: string;
}

export interface PatientCreate {
  nom: string;
  prenom: string;
  telephone?: string | null;
  email?: string | null;
  adresse?: string | null;
  code_postal?: string | null;
  ville?: string | null;
}

export const patientsApi = {
  list: (token: string, params?: { skip?: number; limit?: number; actif_only?: boolean }) => {
    const sp = new URLSearchParams();
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    if (params?.actif_only != null) sp.set("actif_only", String(params.actif_only));
    const q = sp.toString();
    return api.get<PaginatedResponse<Patient>>(`/patients${q ? `?${q}` : ""}`, token);
  },
  get: (id: number, token: string) => api.get<Patient>(`/patients/${id}`, token),
  create: (data: PatientCreate, token: string) => api.post<Patient>("/patients", data, token),
  update: (id: number, data: Partial<PatientCreate>, token: string) =>
    api.patch<Patient>(`/patients/${id}`, data, token),
};

// —— Rendez-vous ——
export interface RendezVous {
  id: number;
  patient_id: number;
  praticien_id: number;
  fauteuil_id?: number | null;
  date_debut: string;
  date_fin: string;
  type_creneau: string;
  statut: string;
  actes_prevus?: string | null;
  notes?: string | null;
  motif_annulation?: string | null;
}

export interface RendezVousCreate {
  patient_id: number;
  praticien_id: number;
  fauteuil_id?: number | null;
  date_debut: string;
  date_fin: string;
  type_creneau?: string;
  actes_prevus?: string | null;
  notes?: string | null;
}

export const rendezVousApi = {
  list: (
    token: string,
    params: { praticien_id: number; date_debut: string; date_fin: string; skip?: number; limit?: number }
  ) => {
    const sp = new URLSearchParams({
      praticien_id: String(params.praticien_id),
      date_debut: params.date_debut,
      date_fin: params.date_fin,
    });
    if (params.skip != null) sp.set("skip", String(params.skip));
    if (params.limit != null) sp.set("limit", String(params.limit));
    return api.get<PaginatedResponse<RendezVous>>(`/rendez-vous?${sp}`, token);
  },
  get: (id: number, token: string) => api.get<RendezVous>(`/rendez-vous/${id}`, token),
  create: (data: RendezVousCreate, token: string) =>
    api.post<RendezVous>("/rendez-vous", data, token),
  update: (id: number, data: Partial<RendezVousCreate & { statut?: string }>, token: string) =>
    api.patch<RendezVous>(`/rendez-vous/${id}`, data, token),
  annuler: (id: number, motif_annulation: string, token: string) =>
    api.post<RendezVous>(`/rendez-vous/${id}/annuler`, { motif_annulation }, token),
};

// —— Actes ——
export interface Acte {
  id: number;
  code: string;
  libelle: string;
  duree_minutes: number;
  taux_horaire_cible?: number | null;
  categorie: string;
  actif: boolean;
}

export interface ActeCreate {
  code: string;
  libelle: string;
  duree_minutes?: number;
  taux_horaire_cible?: number | null;
  categorie?: string;
}

export const actesApi = {
  list: (token: string, params?: { skip?: number; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    const q = sp.toString();
    return api.get<PaginatedResponse<Acte>>(`/actes${q ? `?${q}` : ""}`, token);
  },
  get: (id: number, token: string) => api.get<Acte>(`/actes/${id}`, token),
  create: (data: ActeCreate, token: string) => api.post<Acte>("/actes", data, token),
  update: (id: number, data: Partial<ActeCreate & { actif?: boolean }>, token: string) =>
    api.patch<Acte>(`/actes/${id}`, data, token),
};

// —— Praticiens ——
export interface Praticien {
  id: number;
  utilisateur_id: number;
  rpps?: string | null;
  specialites?: string | null;
  plages_urgences_par_jour?: string | null;
  taux_horaire_cible?: number | null;
}

export interface PraticienCreate {
  utilisateur_id: number;
  rpps?: string | null;
  specialites?: string | null;
  plages_urgences_par_jour?: string | null;
  taux_horaire_cible?: number | null;
}

export const praticiensApi = {
  list: (token: string, params?: { skip?: number; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    const q = sp.toString();
    return api.get<PaginatedResponse<Praticien>>(`/praticiens${q ? `?${q}` : ""}`, token);
  },
  get: (id: number, token: string) => api.get<Praticien>(`/praticiens/${id}`, token),
  create: (data: PraticienCreate, token: string) =>
    api.post<Praticien>("/praticiens", data, token),
  update: (id: number, data: Partial<PraticienCreate>, token: string) =>
    api.patch<Praticien>(`/praticiens/${id}`, data, token),
};

// —— Cabinets ——
export interface Cabinet {
  id: number;
  raison_sociale: string;
  adresse?: string | null;
  code_postal?: string | null;
  ville?: string | null;
  telephone?: string | null;
  email?: string | null;
  siret?: string | null;
  horaires_ouverture?: string | null;
  jours_feries?: string | null;
  created_at: string;
  updated_at: string;
}

export interface Fauteuil {
  id: number;
  cabinet_id: number;
  libelle: string;
  localisation?: string | null;
}

export const cabinetsApi = {
  list: (token: string, params?: { skip?: number; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    const q = sp.toString();
    return api.get<PaginatedResponse<Cabinet>>(`/cabinets${q ? `?${q}` : ""}`, token);
  },
  get: (id: number, token: string) => api.get<Cabinet>(`/cabinets/${id}`, token),
  create: (data: Omit<Cabinet, "id" | "created_at" | "updated_at">, token: string) =>
    api.post<Cabinet>("/cabinets", data, token),
  update: (id: number, data: Partial<Cabinet>, token: string) =>
    api.patch<Cabinet>(`/cabinets/${id}`, data, token),
  listFauteuils: (cabinetId: number, token: string) =>
    api.get<PaginatedResponse<Fauteuil>>(`/cabinets/${cabinetId}/fauteuils`, token),
  addFauteuil: (cabinetId: number, data: { libelle: string; localisation?: string | null }, token: string) =>
    api.post<Fauteuil>(`/cabinets/${cabinetId}/fauteuils`, data, token),
};

// —— Devis ——
export interface LigneDevis {
  id: number;
  devis_id: number;
  acte_id?: number | null;
  libelle: string;
  quantite: number;
  prix_unitaire: number;
  dents?: string | null;
}

export interface Devis {
  id: number;
  patient_id: number;
  praticien_id: number;
  date_creation: string;
  date_validite?: string | null;
  statut: string;
  total_ttc?: number | null;
  reste_a_charge_estime?: number | null;
  lignes: LigneDevis[];
  created_at: string;
  updated_at: string;
}

export interface LigneDevisCreate {
  acte_id?: number | null;
  libelle: string;
  quantite?: number;
  prix_unitaire: number;
  dents?: string | null;
}

export interface DevisCreate {
  patient_id: number;
  praticien_id: number;
  date_creation: string;
  date_validite?: string | null;
  statut?: string;
  lignes?: LigneDevisCreate[];
  total_ttc?: number | null;
  reste_a_charge_estime?: number | null;
}

export const devisApi = {
  listByPatient: (patientId: number, token: string, params?: { skip?: number; limit?: number }) => {
    const sp = new URLSearchParams({ patient_id: String(patientId) });
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    return api.get<PaginatedResponse<Devis>>(`/devis?${sp}`, token);
  },
  get: (id: number, token: string) => api.get<Devis>(`/devis/${id}`, token),
  create: (data: DevisCreate, token: string) => api.post<Devis>("/devis", data, token),
  update: (id: number, data: Partial<DevisCreate>, token: string) =>
    api.patch<Devis>(`/devis/${id}`, data, token),
};

// —— Paiements ——
export interface Paiement {
  id: number;
  patient_id: number;
  date_paiement: string;
  montant: number;
  mode: string;
  reference?: string | null;
  created_at: string;
}

export interface PaiementCreate {
  patient_id: number;
  date_paiement: string;
  montant: number;
  mode: string;
  reference?: string | null;
}

export const paiementsApi = {
  listByPatient: (patientId: number, token: string, params?: { skip?: number; limit?: number }) => {
    const sp = new URLSearchParams({ patient_id: String(patientId) });
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    return api.get<PaginatedResponse<Paiement>>(`/paiements?${sp}`, token);
  },
  create: (data: PaiementCreate, token: string) => api.post<Paiement>("/paiements", data, token),
  contrepasser: (paiementId: number, motif: string, token: string) =>
    api.post<Paiement>(`/paiements/${paiementId}/contrepasser`, { motif }, token),
};

// —— Plans de traitement ——
export interface PlanTraitement {
  id: number;
  patient_id: number;
  statut: string;
  contenu_sequences?: string | null;
  motif_abandon?: string | null;
  created_at: string;
  updated_at: string;
}

export const plansTraitementApi = {
  list: (token: string, params?: { patient_id?: number; skip?: number; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.patient_id != null) sp.set("patient_id", String(params.patient_id));
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    const q = sp.toString();
    return api.get<PaginatedResponse<PlanTraitement>>(`/plans-traitement${q ? `?${q}` : ""}`, token);
  },
  get: (id: number, token: string) => api.get<PlanTraitement>(`/plans-traitement/${id}`, token),
  create: (data: { patient_id: number; statut?: string; contenu_sequences?: string | null }, token: string) =>
    api.post<PlanTraitement>("/plans-traitement", data, token),
  update: (id: number, data: Partial<PlanTraitement>, token: string) =>
    api.patch<PlanTraitement>(`/plans-traitement/${id}`, data, token),
};

// —— Documents ——
export interface Document {
  id: number;
  patient_id: number;
  type_document: string;
  chemin_fichier: string;
  date_document?: string | null;
  auteur_id?: number | null;
  created_at: string;
}

export const documentsApi = {
  list: (token: string, params?: { patient_id?: number; skip?: number; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.patient_id != null) sp.set("patient_id", String(params.patient_id));
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    const q = sp.toString();
    return api.get<PaginatedResponse<Document>>(`/documents${q ? `?${q}` : ""}`, token);
  },
  get: (id: number, token: string) => api.get<Document>(`/documents/${id}`, token),
  create: (data: Omit<Document, "id" | "created_at">, token: string) =>
    api.post<Document>("/documents", data, token),
  update: (id: number, data: Partial<Document>, token: string) =>
    api.patch<Document>(`/documents/${id}`, data, token),
  delete: (id: number, token: string) => api.delete(`/documents/${id}`, token),
};

// —— Rappels ——
export interface Rappel {
  id: number;
  patient_id: number;
  type_rappel: string;
  date_prevue?: string | null;
  envoye: boolean;
  canal?: string | null;
  created_at: string;
}

export const rappelsApi = {
  list: (token: string, params?: { patient_id?: number; skip?: number; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.patient_id != null) sp.set("patient_id", String(params.patient_id));
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    const q = sp.toString();
    return api.get<PaginatedResponse<Rappel>>(`/rappels${q ? `?${q}` : ""}`, token);
  },
  get: (id: number, token: string) => api.get<Rappel>(`/rappels/${id}`, token),
  create: (data: Omit<Rappel, "id" | "created_at">, token: string) =>
    api.post<Rappel>("/rappels", data, token),
  update: (id: number, data: Partial<Rappel>, token: string) =>
    api.patch<Rappel>(`/rappels/${id}`, data, token),
};

// —— Protocoles ——
export interface Protocole {
  id: number;
  nom: string;
  categorie: string;
  contenu?: string | null;
  version?: string | null;
  created_at: string;
  updated_at: string;
}

export const protocolesApi = {
  list: (token: string, params?: { skip?: number; limit?: number }) => {
    const sp = new URLSearchParams();
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    const q = sp.toString();
    return api.get<PaginatedResponse<Protocole>>(`/protocoles${q ? `?${q}` : ""}`, token);
  },
  get: (id: number, token: string) => api.get<Protocole>(`/protocoles/${id}`, token),
  create: (data: Omit<Protocole, "id" | "created_at" | "updated_at">, token: string) =>
    api.post<Protocole>("/protocoles", data, token),
  update: (id: number, data: Partial<Protocole>, token: string) =>
    api.patch<Protocole>(`/protocoles/${id}`, data, token),
};

// —— Indicateurs ——
export interface IndicateursResponse {
  ca?: number;
  taux_horaire?: number;
  occupation?: { nb_rdv: number; heures: number; patients_distincts: number };
  impayes?: { patient_id: number; solde: number }[];
}

export const indicateursApi = {
  get: (
    token: string,
    params?: { date_debut?: string; date_fin?: string; praticien_id?: number }
  ) => {
    const sp = new URLSearchParams();
    if (params?.date_debut) sp.set("date_debut", params.date_debut);
    if (params?.date_fin) sp.set("date_fin", params.date_fin);
    if (params?.praticien_id != null) sp.set("praticien_id", String(params.praticien_id));
    const q = sp.toString();
    return api.get<IndicateursResponse>(`/indicateurs${q ? `?${q}` : ""}`, token);
  },
};

// —— Admin ——
export interface AuditLogEntry {
  id: number;
  utilisateur_id: number | null;
  action: string;
  table_concernée: string;
  enregistrement_id: number | null;
  date_action: string;
}

export const adminApi = {
  auditLogs: (
    token: string,
    params?: { table?: string; utilisateur_id?: number; since?: string; skip?: number; limit?: number }
  ) => {
    const sp = new URLSearchParams();
    if (params?.table) sp.set("table", params.table);
    if (params?.utilisateur_id != null) sp.set("utilisateur_id", String(params.utilisateur_id));
    if (params?.since) sp.set("since", params.since);
    if (params?.skip != null) sp.set("skip", String(params.skip));
    if (params?.limit != null) sp.set("limit", String(params.limit));
    const q = sp.toString();
    return api.get<PaginatedResponse<AuditLogEntry>>(`/admin/audit-logs${q ? `?${q}` : ""}`, token);
  },
  exportPatient: (patientId: number, token: string) =>
    api.get<Record<string, unknown>>(`/admin/patients/${patientId}/export`, token),
};
