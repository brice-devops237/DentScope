import { useEffect, useState } from "react";
import { Card, EmptyState, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { documentsApi, type Document } from "../services/api";
import styles from "./Documents.module.css";

export function DocumentsList() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<Document[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    documentsApi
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
        title="Documents"
        description="Documents patients (factures, attestations, etc.)."
      />

      {error ? (
        <div className={styles.error} role="alert">
          {error}
        </div>
      ) : null}

      <p className={styles.count}>
        {total} document{total !== 1 ? "s" : ""}
      </p>

      {items.length === 0 ? (
        <EmptyState
          icon="▧"
          title="Aucun document"
          description="Les documents sont rattachés aux dossiers patients."
        />
      ) : (
        <ul className={styles.list}>
          {items.map((d) => (
            <li key={d.id}>
              <Card variant="outlined" padding="md">
                <div className={styles.type}>{d.type_document}</div>
                <p className={styles.meta}>Patient #{d.patient_id} · {d.chemin_fichier}</p>
              </Card>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
