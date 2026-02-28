import { useEffect, useState } from "react";
import { Badge, Card, EmptyState, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { plansTraitementApi, type PlanTraitement } from "../services/api";
import styles from "./PlansTraitement.module.css";

export function PlansTraitementList() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<PlanTraitement[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    plansTraitementApi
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
        title="Plans de traitement"
        description="Suivi des plans et séquences de soins par patient."
      />

      {error ? (
        <div className={styles.error} role="alert">
          {error}
        </div>
      ) : null}

      <p className={styles.count}>
        {total} plan{total !== 1 ? "s" : ""}
      </p>

      {items.length === 0 ? (
        <EmptyState
          icon="▦"
          title="Aucun plan de traitement"
          description="Les plans sont créés depuis la fiche patient."
        />
      ) : (
        <ul className={styles.list}>
          {items.map((p) => (
            <li key={p.id}>
              <Card variant="outlined" padding="md">
                <div className={styles.row}>
                  <span className={styles.id}>Plan #{p.id}</span>
                  <Badge
                    variant={
                      p.statut === "valide"
                        ? "success"
                        : p.statut === "abandonne"
                          ? "error"
                          : "default"
                    }
                  >
                    {p.statut}
                  </Badge>
                </div>
                <p className={styles.meta}>Patient #{p.patient_id}</p>
              </Card>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
