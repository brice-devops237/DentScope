import { useEffect, useState } from "react";
import { Card, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { rendezVousApi, type RendezVous } from "../services/api";
import styles from "./RendezVous.module.css";

export function RendezVousList() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<RendezVous[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [praticienId] = useState(1);
  const [dateDebut, setDateDebut] = useState(() => {
    const d = new Date();
    d.setHours(0, 0, 0, 0);
    return d.toISOString().slice(0, 10);
  });
  const [dateFin, setDateFin] = useState(() => {
    const d = new Date();
    d.setDate(d.getDate() + 7);
    d.setHours(23, 59, 59, 999);
    return d.toISOString().slice(0, 10);
  });

  useEffect(() => {
    load();
  }, []);

  function load() {
    const token = getToken();
    if (!token) return;
    setLoading(true);
    setError("");
    rendezVousApi
      .list(token, {
        praticien_id: praticienId,
        date_debut: dateDebut + "T00:00:00",
        date_fin: dateFin + "T23:59:59",
        limit: 100,
      })
      .then((res) => setItems(res.items))
      .catch((err: { detail?: string }) => setError(err?.detail ?? "Erreur"))
      .finally(() => setLoading(false));
  }

  return (
    <div className={styles.page}>
      <PageHeader
        title="Rendez-vous"
        description="Agenda par praticien et période."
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

      {error ? <p className={styles.error} role="alert">{error}</p> : null}

      {loading ? (
        <div className={styles.center}>
          <Spinner size="lg" />
        </div>
      ) : (
        <ul className={styles.list}>
          {items.map((rdv) => (
            <li key={rdv.id}>
              <Card variant="outlined" padding="md">
                <div className={styles.row}>
                  <span className={styles.time}>
                    {new Date(rdv.date_debut).toLocaleTimeString("fr-FR", {
                      hour: "2-digit",
                      minute: "2-digit",
                    })}
                    –{" "}
                    {new Date(rdv.date_fin).toLocaleTimeString("fr-FR", {
                      hour: "2-digit",
                      minute: "2-digit",
                    })}
                  </span>
                  <span className={styles.statut}>{rdv.statut}</span>
                </div>
                <p className={styles.muted}>
                  Patient #{rdv.patient_id} · {rdv.type_creneau}
                </p>
              </Card>
            </li>
          ))}
        </ul>
      )}

      {!loading && items.length === 0 && !error ? (
        <p className={styles.empty}>Aucun rendez-vous sur cette période.</p>
      ) : null}
    </div>
  );
}
