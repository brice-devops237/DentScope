import { Link } from "react-router-dom";
import { Card } from "../components/ui";
import styles from "./MenuPage.module.css";

const sections = [
  {
    title: "Agenda & dossiers",
    links: [
      { to: "/", label: "Tableau de bord" },
      { to: "/patients", label: "Patients" },
      { to: "/rendez-vous", label: "Rendez-vous" },
    ],
  },
  {
    title: "Nomenclature & facturation",
    links: [
      { to: "/actes", label: "Actes" },
      { to: "/devis", label: "Devis" },
      { to: "/paiements", label: "Paiements" },
    ],
  },
  {
    title: "Structure",
    links: [
      { to: "/cabinets", label: "Cabinets" },
      { to: "/praticiens", label: "Praticiens" },
    ],
  },
  {
    title: "Suivi patient",
    links: [
      { to: "/plans-traitement", label: "Plans de traitement" },
      { to: "/documents", label: "Documents" },
      { to: "/rappels", label: "Rappels" },
      { to: "/protocoles", label: "Protocoles" },
    ],
  },
  {
    title: "Admin",
    links: [
      { to: "/indicateurs", label: "Indicateurs" },
      { to: "/admin", label: "Audit & export" },
    ],
  },
];

export function MenuPage() {
  return (
    <div className={styles.page}>
      <h2 className={styles.title}>Menu</h2>
      <p className={styles.subtitle}>Accédez à tous les modules de l’application.</p>
      <div className={styles.grid}>
        {sections.map((section) => (
          <Card key={section.title} variant="outlined" padding="md">
            <h3 className={styles.sectionTitle}>{section.title}</h3>
            <ul className={styles.links}>
              {section.links.map(({ to, label }) => (
                <li key={to}>
                  <Link to={to} className={styles.link}>
                    {label}
                  </Link>
                </li>
              ))}
            </ul>
          </Card>
        ))}
      </div>
    </div>
  );
}
