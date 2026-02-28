import { useEffect, useState } from "react";
import { Badge, Card, EmptyState, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { rappelsApi, type Rappel } from "../services/api";
import styles from "./Rappels.module.css";

export function RappelsList() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<Rappel[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    rappelsApi
      .list(token, { limit: 100 })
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
        title="Rappels"
        description="Rappels patients (contrôles, rendez-vous)."
      />

      {error ? (
        <div className={styles.error} role="alert">
          {error}
        </div>
      ) : null}

      <p className={styles.count}>
        {total} rappel{total !== 1 ? "s" : ""}
      </p>

      {items.length === 0 ? (
        <EmptyState
          icon="✉"
          title="Aucun rappel"
          description="Les rappels sont créés depuis les dossiers patients ou le planning."
        />
      ) : (
        <ul className={styles.list}>
          {items.map((r) => (
            <li key={r.id}>
              <Card variant="outlined" padding="md">
                <div className={styles.row}>
                  <span className={styles.type}>{r.type_rappel}</span>
                  <Badge variant={r.envoye ? "success" : "default"}>
                    {r.envoye ? "Envoyé" : "À envoyer"}
                  </Badge>
                </div>
                <p className={styles.meta}>
                  Patient #{r.patient_id}
                  {r.date_prevue ? ` · ${new Date(r.date_prevue).toLocaleDateString("fr-FR")}` : ""}
                </p>
              </Card>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
