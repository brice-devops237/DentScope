import { useEffect, useState } from "react";
import { Card, EmptyState, PageHeader, Spinner } from "../components/ui";
import { useAuth } from "../contexts/AuthContext";
import { adminApi, type AuditLogEntry } from "../services/api";
import styles from "./Admin.module.css";

export function AdminPage() {
  const { getToken } = useAuth();
  const [items, setItems] = useState<AuditLogEntry[]>([]);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    adminApi
      .auditLogs(token, { limit: 50 })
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
        title="Administration"
        description="Audit des actions et export dossier patient (RGPD)."
      />

      {error ? (
        <div className={styles.error} role="alert">
          {error}
        </div>
      ) : null}

      <section className={styles.section}>
        <h3 className={styles.sectionTitle}>Journal d’audit</h3>
        <p className={styles.count}>
          {total} entrée{total !== 1 ? "s" : ""}
        </p>
        {items.length === 0 ? (
          <EmptyState
            icon="⚙"
            title="Aucune entrée d’audit"
            description="Les actions sensibles (modifications patients, etc.) sont enregistrées ici."
          />
        ) : (
          <ul className={styles.list}>
            {items.map((e) => (
              <li key={e.id}>
                <Card variant="outlined" padding="sm">
                  <div className={styles.row}>
                    <span className={styles.action}>{e.action}</span>
                    <span className={styles.table}>{e.table_concernée}</span>
                  </div>
                  <p className={styles.meta}>
                    {e.date_action ? new Date(e.date_action).toLocaleString("fr-FR") : ""}
                    {e.utilisateur_id != null ? ` · Utilisateur #${e.utilisateur_id}` : ""}
                    {e.enregistrement_id != null ? ` · Enregistrement #${e.enregistrement_id}` : ""}
                  </p>
                </Card>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className={styles.section}>
        <h3 className={styles.sectionTitle}>Export dossier patient</h3>
        <p className={styles.hint}>
          Réservé admin et praticiens. Utilisez la fiche patient pour exporter son dossier (RGPD).
        </p>
      </section>
    </div>
  );
}
