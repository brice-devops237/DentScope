import { useEffect, useState } from "react";
import { Card, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { indicateursApi } from "../services/api";
import styles from "./Indicateurs.module.css";

export function IndicateursPage() {
  const { getToken } = useAuth();
  const [data, setData] = useState<{
    ca?: number;
    taux_horaire?: number;
    occupation?: { nb_rdv: number; heures: number; patients_distincts: number };
    impayes?: { patient_id: number; solde: number }[];
  } | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [dateDebut, setDateDebut] = useState(() => {
    const d = new Date();
    d.setMonth(d.getMonth() - 1);
    return d.toISOString().slice(0, 10);
  });
  const [dateFin, setDateFin] = useState(() => new Date().toISOString().slice(0, 10));

  function load() {
    const token = getToken();
    if (!token) return;
    setLoading(true);
    setError("");
    indicateursApi
      .get(token, { date_debut: dateDebut, date_fin: dateFin })
      .then(setData)
      .catch((err: { detail?: string }) => setError(err?.detail ?? "Erreur"))
      .finally(() => setLoading(false));
  }

  useEffect(() => {
    load();
  }, []);

  return (
    <div className={styles.page}>
      <PageHeader
        title="Indicateurs"
        description="Chiffre d’affaires, taux horaire, occupation, impayés."
      />

      <div className={styles.filters}>
        <input
          type="date"
          value={dateDebut}
          onChange={(e) => setDateDebut(e.target.value)}
          className={styles.input}
        />
        <input
          type="date"
          value={dateFin}
          onChange={(e) => setDateFin(e.target.value)}
          className={styles.input}
        />
        <button type="button" onClick={load} className={styles.btn}>
          Actualiser
        </button>
      </div>

      {error ? (
        <div className={styles.error} role="alert">
          {error}
        </div>
      ) : null}

      {loading ? (
        <div className={styles.center}>
          <Spinner size="lg" />
        </div>
      ) : data ? (
        <div className={styles.grid}>
          {data.ca != null && (
            <Card variant="elevated" padding="md">
              <div className={styles.cardLabel}>Chiffre d’affaires</div>
              <div className={styles.cardValue}>{Number(data.ca).toFixed(2)} €</div>
            </Card>
          )}
          {data.taux_horaire != null && (
            <Card variant="elevated" padding="md">
              <div className={styles.cardLabel}>Taux horaire</div>
              <div className={styles.cardValue}>{Number(data.taux_horaire).toFixed(2)} €/h</div>
            </Card>
          )}
          {data.occupation && (
            <Card variant="elevated" padding="md">
              <div className={styles.cardLabel}>Occupation</div>
              <div className={styles.cardValue}>
                {data.occupation.nb_rdv} RDV · {data.occupation.heures} h
              </div>
              <div className={styles.cardMeta}>
                {data.occupation.patients_distincts} patient(s) distinct(s)
              </div>
            </Card>
          )}
          {data.impayes && data.impayes.length > 0 && (
            <Card variant="outlined" padding="md" className={styles.fullWidth}>
              <div className={styles.cardLabel}>Impayés</div>
              <ul className={styles.impayesList}>
                {data.impayes.map((i) => (
                  <li key={i.patient_id}>
                    Patient #{i.patient_id} : <strong>{Number(i.solde).toFixed(2)} €</strong>
                  </li>
                ))}
              </ul>
            </Card>
          )}
        </div>
      ) : null}
    </div>
  );
}
