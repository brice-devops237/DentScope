import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  Badge,
  Card,
  EmptyState,
  PageHeader,
  Spinner,
} from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { actesApi, type Acte } from "../services/api";
import styles from "./Actes.module.css";

export function ActesList() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<Acte[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    actesApi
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
        title="Nomenclature des actes"
        description="Gestion des actes et tarifs."
      />

      {error ? (
        <div className={styles.error} role="alert">
          {error}
        </div>
      ) : null}

      <p className={styles.count}>
        {total} acte{total !== 1 ? "s" : ""} dans la nomenclature
      </p>

      {items.length === 0 ? (
        <EmptyState
          icon="◆"
          title="Aucun acte"
          description="Ajoutez des actes à la nomenclature pour les utiliser dans les devis et traitements."
        />
      ) : (
        <ul className={styles.list}>
          {items.map((a) => (
            <li key={a.id}>
              <Card variant="outlined" padding="md">
                <div className={styles.row}>
                  <div>
                    <span className={styles.code}>{a.code}</span>
                    <span className={styles.libelle}>{a.libelle}</span>
                  </div>
                  <Badge variant={a.actif ? "primary" : "default"}>
                    {a.actif ? "Actif" : "Inactif"}
                  </Badge>
                </div>
                <div className={styles.meta}>
                  {a.duree_minutes} min
                  {a.taux_horaire_cible != null
                    ? ` · ${Number(a.taux_horaire_cible).toFixed(0)} €/h`
                    : ""}
                  {a.categorie ? ` · ${a.categorie}` : ""}
                </div>
              </Card>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
