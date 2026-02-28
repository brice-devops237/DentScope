import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Card, EmptyState, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { praticiensApi, type Praticien } from "../services/api";
import styles from "./Praticiens.module.css";

export function PraticiensList() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<Praticien[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    praticiensApi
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
        title="Praticiens"
        description="Liste des praticiens du cabinet."
      />

      {error ? (
        <div className={styles.error} role="alert">
          {error}
        </div>
      ) : null}

      <p className={styles.count}>
        {total} praticien{total !== 1 ? "s" : ""}
      </p>

      {items.length === 0 ? (
        <EmptyState
          icon="◇"
          title="Aucun praticien"
          description="Les praticiens sont liés aux utilisateurs. Créez d’abord un utilisateur puis associez-le en tant que praticien."
        />
      ) : (
        <ul className={styles.list}>
          {items.map((p) => (
            <li key={p.id}>
              <Card variant="outlined" padding="md">
                <div className={styles.row}>
                  <span className={styles.id}>#{p.id}</span>
                  <span className={styles.muted}>Utilisateur #{p.utilisateur_id}</span>
                </div>
                {p.specialites ? (
                  <p className={styles.meta}>{p.specialites}</p>
                ) : null}
                {p.taux_horaire_cible != null ? (
                  <p className={styles.meta}>
                    Taux horaire cible : {Number(p.taux_horaire_cible).toFixed(0)} €/h
                  </p>
                ) : null}
              </Card>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
