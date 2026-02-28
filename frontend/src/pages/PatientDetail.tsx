import { useEffect, useState } from "react";
import { Link, useParams, useNavigate } from "react-router-dom";
import { Card, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { patientsApi, type Patient } from "../services/api";
import styles from "./PatientDetail.module.css";

export function PatientDetail() {
  const { id } = useParams<"id">();
  const navigate = useNavigate();
  const { getToken } = useAuth();
  const [patient, setPatient] = useState<Patient | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!id) return;
    const token = getToken();
    if (!token) return;
    patientsApi
      .get(Number(id), token)
      .then(setPatient)
      .catch((err: { detail?: string }) => setError(err?.detail ?? "Erreur"))
      .finally(() => setLoading(false));
  }, [id, getToken]);

  if (loading) {
    return (
      <div className={styles.center}>
        <Spinner size="lg" />
      </div>
    );
  }

  if (error || !patient) {
    return (
      <div className={styles.page}>
        <p className={styles.error} role="alert">{error || "Patient introuvable."}</p>
        <Link to="/patients">← Retour à la liste</Link>
      </div>
    );
  }

  return (
    <div className={styles.page}>
      <PageHeader
        title={`${patient.prenom} ${patient.nom}`}
        description="Fiche patient"
        action={
          <Link to={`/patients/${id}/modifier`} className={styles.btnSecondary}>
            Modifier
          </Link>
        }
      />

      <div className={styles.back}>
        <Link to="/patients">← Liste des patients</Link>
      </div>

      <Card variant="elevated" padding="md" className={styles.card}>
        <h3 className={styles.cardTitle}>Coordonnées</h3>
        <dl className={styles.dl}>
          {patient.telephone ? (
            <>
              <dt>Téléphone</dt>
              <dd>{patient.telephone}</dd>
            </>
          ) : null}
          {patient.email ? (
            <>
              <dt>Email</dt>
              <dd><a href={`mailto:${patient.email}`}>{patient.email}</a></dd>
            </>
          ) : null}
          {(patient.adresse || patient.code_postal || patient.ville) ? (
            <>
              <dt>Adresse</dt>
              <dd>
                {[patient.adresse, patient.code_postal, patient.ville].filter(Boolean).join(", ")}
              </dd>
            </>
          ) : null}
        </dl>
      </Card>

      <Card variant="outlined" padding="md" className={styles.card}>
        <h3 className={styles.cardTitle}>Dossier</h3>
        <p className={styles.muted}>Devis et paiements rattachés à ce patient.</p>
        <div className={styles.dossierLinks}>
          <button
            type="button"
            className={styles.dossierBtn}
            onClick={() => navigate("/devis", { state: { patientId: id } })}
          >
            Devis
          </button>
          <button
            type="button"
            className={styles.dossierBtn}
            onClick={() => navigate("/paiements", { state: { patientId: id } })}
          >
            Paiements
          </button>
        </div>
      </Card>
    </div>
  );
}
