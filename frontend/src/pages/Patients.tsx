import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Card, EmptyState, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { patientsApi, type Patient } from "../services/api";
import styles from "./Patients.module.css";

export function PatientsList() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<Patient[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    patientsApi
      .list(token, { skip: 0, limit: 50 })
      .then((res) => {
        setItems(res.items);
        setTotal(res.total);
      })
      .catch((err: { detail?: string }) => setError(err?.detail ?? "Erreur"))
      .finally(() => setLoading(false));
  }, [getToken]);

  if (loading) {
    return (
      <div className={styles.center}>
        <Spinner size="lg" />
      </div>
    );
  }

  return (
    <div className={styles.page}>
      <PageHeader
        title="Patients"
        description="Dossiers patients et suivi."
        action={
          <Link to="/patients/nouveau" className={styles.btnPrimary}>
            Nouveau patient
          </Link>
        }
      />

      {error ? (
        <p className={styles.error} role="alert">{error}</p>
      ) : null}

      <p className={styles.count}>{total} patient{total !== 1 ? "s" : ""}</p>

      <ul className={styles.list}>
        {items.map((p) => (
          <li key={p.id}>
            <Link to={`/patients/${p.id}`} className={styles.link}>
              <Card variant="outlined" padding="md">
                <div className={styles.row}>
                  <span className={styles.name}>
                    {p.prenom} {p.nom}
                  </span>
                  {p.telephone ? (
                    <span className={styles.muted}>{p.telephone}</span>
                  ) : null}
                </div>
                {p.email ? (
                  <span className={styles.muted}>{p.email}</span>
                ) : null}
              </Card>
            </Link>
          </li>
        ))}
      </ul>
      {items.length === 0 && !error ? (
        <EmptyState
          icon="◇"
          title="Aucun patient"
          description="Créez le premier dossier patient pour commencer."
          action={
            <Link to="/patients/nouveau" className={styles.btnPrimary}>
              Nouveau patient
            </Link>
          }
        />
      ) : null}
    </div>
  );
}
