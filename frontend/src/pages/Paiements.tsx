import { EmptyState, PageHeader } from "../components/ui";
import { Link } from "react-router-dom";
import styles from "./Paiements.module.css";

export function PaiementsList() {
  return (
    <div className={styles.page}>
      <PageHeader
        title="Paiements"
        description="Les encaissements sont rattachés aux dossiers patients."
      />
      <EmptyState
        icon="¤"
        title="Paiements par patient"
        description="Consultez et enregistrez les paiements depuis la fiche de chaque patient."
        action={
          <Link to="/patients" className={styles.link}>
            Voir les patients
          </Link>
        }
      />
    </div>
  );
}
