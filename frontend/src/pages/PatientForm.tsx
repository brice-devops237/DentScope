import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { Button, Input, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { patientsApi, type PatientCreate } from "../services/api";
import styles from "./PatientForm.module.css";

export function PatientForm() {
  const { id } = useParams<"id">();
  const isEdit = Boolean(id);
  const navigate = useNavigate();
  const { getToken } = useAuth();
  const [loading, setLoading] = useState(false);
  const [loadPatient, setLoadPatient] = useState(isEdit);
  const [error, setError] = useState("");
  const [form, setForm] = useState<PatientCreate>({
    nom: "",
    prenom: "",
    telephone: "",
    email: "",
    adresse: "",
    code_postal: "",
    ville: "",
  });

  useEffect(() => {
    if (!isEdit || !id) return;
    const token = getToken();
    if (!token) return;
    patientsApi
      .get(Number(id), token)
      .then((p) =>
        setForm({
          nom: p.nom,
          prenom: p.prenom,
          telephone: p.telephone ?? "",
          email: p.email ?? "",
          adresse: p.adresse ?? "",
          code_postal: p.code_postal ?? "",
          ville: p.ville ?? "",
        })
      )
      .catch(() => setError("Patient introuvable"))
      .finally(() => setLoadPatient(false));
  }, [isEdit, id, getToken]);

  function update(field: keyof PatientCreate, value: string | null) {
    setForm((prev) => ({ ...prev, [field]: value || "" }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    const token = getToken();
    if (!token) {
      setError("Non connecté");
      setLoading(false);
      return;
    }
    const payload = { ...form, nom: form.nom.trim(), prenom: form.prenom.trim() };
    try {
      if (isEdit && id) {
        await patientsApi.update(Number(id), payload, token);
        navigate(`/patients/${id}`, { replace: true });
      } else {
        const created = await patientsApi.create(payload, token);
        navigate(`/patients/${created.id}`, { replace: true });
      }
    } catch (err: unknown) {
      const msg =
        err && typeof err === "object" && "detail" in err
          ? String((err as { detail: unknown }).detail)
          : "Erreur lors de l'enregistrement";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  if (loadPatient) {
    return (
      <div className={styles.center}>
        <Spinner size="lg" />
      </div>
    );
  }

  return (
    <div className={styles.page}>
      <h2 className={styles.title}>{isEdit ? "Modifier le patient" : "Nouveau patient"}</h2>

      <form onSubmit={handleSubmit} className={styles.form}>
        <Input
          label="Nom"
          value={form.nom}
          onChange={(e) => update("nom", e.target.value)}
          required
          disabled={loading}
        />
        <Input
          label="Prénom"
          value={form.prenom}
          onChange={(e) => update("prenom", e.target.value)}
          required
          disabled={loading}
        />
        <Input
          label="Téléphone"
          type="tel"
          value={form.telephone ?? ""}
          onChange={(e) => update("telephone", e.target.value)}
          disabled={loading}
        />
        <Input
          label="Email"
          type="email"
          value={form.email ?? ""}
          onChange={(e) => update("email", e.target.value)}
          disabled={loading}
        />
        <Input
          label="Adresse"
          value={form.adresse ?? ""}
          onChange={(e) => update("adresse", e.target.value)}
          disabled={loading}
        />
        <div className={styles.row}>
          <Input
            label="Code postal"
            value={form.code_postal ?? ""}
            onChange={(e) => update("code_postal", e.target.value)}
            disabled={loading}
          />
          <Input
            label="Ville"
            value={form.ville ?? ""}
            onChange={(e) => update("ville", e.target.value)}
            disabled={loading}
          />
        </div>
        {error ? <p className={styles.error} role="alert">{error}</p> : null}
        <div className={styles.actions}>
          <Button type="button" variant="secondary" onClick={() => navigate("/patients")}>
            Annuler
          </Button>
          <Button type="submit" loading={loading}>
            Enregistrer
          </Button>
        </div>
      </form>
    </div>
  );
}
