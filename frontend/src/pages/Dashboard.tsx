import { Link } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { Card } from "../components/ui";
import styles from "./Dashboard.module.css";

const quickLinks = [
  { to: "/patients", label: "Patients", desc: "Dossiers patients", icon: "◇" },
  { to: "/rendez-vous", label: "Rendez-vous", desc: "Agenda et planning", icon: "▷" },
  { to: "/actes", label: "Actes", desc: "Nomenclature", icon: "◆" },
  { to: "/devis", label: "Devis", desc: "Devis par patient", icon: "▤" },
  { to: "/paiements", label: "Paiements", desc: "Encaissements", icon: "¤" },
  { to: "/cabinets", label: "Cabinets", desc: "Lieux et fauteuils", icon: "▥" },
  { to: "/praticiens", label: "Praticiens", desc: "Équipe", icon: "◇" },
  { to: "/indicateurs", label: "Indicateurs", desc: "CA, occupation", icon: "▩" },
];

export function Dashboard() {
  const { user } = useAuth();

  return (
    <div className={styles.page}>
      <h2 className={styles.title}>Tableau de bord</h2>
      {user ? (
        <p className={styles.welcome}>
          Bienvenue, <strong>{user.prenom} {user.nom}</strong>.
        </p>
      ) : (
        <p className={styles.welcome}>
          Bienvenue sur <strong>DentScope</strong>. Connectez-vous pour accéder aux dossiers et à l’agenda.
        </p>
      )}

      <section className={styles.section}>
        <h3 className={styles.sectionTitle}>Accès rapide</h3>
        <div className={styles.grid}>
          {quickLinks.map(({ to, label, desc, icon }) => (
            <Link key={to} to={to} className={styles.cardLink}>
              <Card variant="elevated" padding="md">
                <span className={styles.cardIcon}>{icon}</span>
                <span className={styles.cardLabel}>{label}</span>
                <span className={styles.cardDesc}>{desc}</span>
              </Card>
            </Link>
          ))}
        </div>
      </section>

      {user ? (
        <section className={styles.section}>
          <Card variant="outlined" padding="md">
            <h3 className={styles.cardTitle}>Votre compte</h3>
            <p className={styles.muted}>{user.email}</p>
            <p className={styles.muted}>Rôle : {user.role}</p>
          </Card>
        </section>
      ) : (
        <section className={styles.section}>
          <Card variant="outlined" padding="md">
            <h3 className={styles.cardTitle}>Connexion</h3>
            <p className={styles.muted}>Accédez à l’application pour gérer les patients, les rendez-vous et la facturation.</p>
            <Link to="/login" className={styles.loginBtn}>
              Se connecter
            </Link>
          </Card>
        </section>
      )}
    </div>
  );
}
