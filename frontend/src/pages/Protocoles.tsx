import { useEffect, useState } from "react";
import { Card, EmptyState, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { protocolesApi, type Protocole } from "../services/api";
import styles from "./Protocoles.module.css";

export function ProtocolesList() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<Protocole[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    protocolesApi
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
        title="Protocoles"
        description="Protocoles de soins et bonnes pratiques."
      />

      {error ? (
        <div className={styles.error} role="alert">
          {error}
        </div>
      ) : null}

      <p className={styles.count}>
        {total} protocole{total !== 1 ? "s" : ""}
      </p>

      {items.length === 0 ? (
        <EmptyState
          icon="▨"
          title="Aucun protocole"
          description="Ajoutez des protocoles pour standardiser les pratiques."
        />
      ) : (
        <ul className={styles.list}>
          {items.map((p) => (
            <li key={p.id}>
              <Card variant="outlined" padding="md">
                <div className={styles.name}>{p.nom}</div>
                <p className={styles.meta}>{p.categorie}{p.version ? ` · v${p.version}` : ""}</p>
              </Card>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
