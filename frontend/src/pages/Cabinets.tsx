import { useEffect, useState } from "react";
import { Card, EmptyState, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { cabinetsApi, type Cabinet } from "../services/api";
import styles from "./Cabinets.module.css";

export function CabinetsList() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<Cabinet[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    cabinetsApi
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
        title="Cabinets"
        description="Lieux d’exercice et fauteuils."
      />

      {error ? (
        <div className={styles.error} role="alert">
          {error}
        </div>
      ) : null}

      <p className={styles.count}>
        {total} cabinet{total !== 1 ? "s" : ""}
      </p>

      {items.length === 0 ? (
        <EmptyState
          icon="▥"
          title="Aucun cabinet"
          description="Ajoutez un cabinet pour gérer les fauteuils et le planning."
        />
      ) : (
        <ul className={styles.list}>
          {items.map((c) => (
            <li key={c.id}>
              <Card variant="outlined" padding="md">
                <div className={styles.name}>{c.raison_sociale}</div>
                {(c.ville || c.code_postal) ? (
                  <p className={styles.meta}>
                    {[c.code_postal, c.ville].filter(Boolean).join(" ")}
                  </p>
                ) : null}
                {c.telephone ? (
                  <p className={styles.meta}>{c.telephone}</p>
                ) : null}
              </Card>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
