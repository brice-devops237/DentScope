import { EmptyState, PageHeader } from "../components/ui";
import { Link } from "react-router-dom";
import styles from "./Devis.module.css";

export function DevisList() {
  return (
    <div className={styles.page}>
      <PageHeader
        title="Devis"
        description="Les devis sont rattachés aux dossiers patients."
      />
      <EmptyState
        icon="▤"
        title="Devis par patient"
        description="Consultez et créez les devis depuis la fiche de chaque patient."
        action={
          <Link to="/patients" className={styles.link}>
            Voir les patients
          </Link>
        }
      />
    </div>
  );
}
