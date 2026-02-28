import { useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../../contexts/AuthContext";
import { Button } from "../ui";
import styles from "./AppLayout.module.css";

/** Liens principaux (bottom nav mobile) */
const mainNavItems = [
  { to: "/", label: "Tableau de bord", icon: "◉" },
  { to: "/patients", label: "Patients", icon: "◇" },
  { to: "/rendez-vous", label: "Rendez-vous", icon: "▷" },
  { to: "/menu", label: "Menu", icon: "☰" },
];

/** Tous les liens pour la sidebar desktop et la page Menu */
const allNavSections: { title: string; items: { to: string; label: string; icon: string }[] }[] = [
  {
    title: "Agenda & dossiers",
    items: [
      { to: "/", label: "Tableau de bord", icon: "◉" },
      { to: "/patients", label: "Patients", icon: "◇" },
      { to: "/rendez-vous", label: "Rendez-vous", icon: "▷" },
    ],
  },
  {
    title: "Nomenclature & facturation",
    items: [
      { to: "/actes", label: "Actes", icon: "◆" },
      { to: "/devis", label: "Devis", icon: "▤" },
      { to: "/paiements", label: "Paiements", icon: "¤" },
    ],
  },
  {
    title: "Structure",
    items: [
      { to: "/cabinets", label: "Cabinets", icon: "▥" },
      { to: "/praticiens", label: "Praticiens", icon: "◇" },
    ],
  },
  {
    title: "Suivi patient",
    items: [
      { to: "/plans-traitement", label: "Plans de traitement", icon: "▦" },
      { to: "/documents", label: "Documents", icon: "▧" },
      { to: "/rappels", label: "Rappels", icon: "✉" },
      { to: "/protocoles", label: "Protocoles", icon: "▨" },
    ],
  },
  {
    title: "Admin",
    items: [
      { to: "/indicateurs", label: "Indicateurs", icon: "▩" },
      { to: "/admin", label: "Audit & export", icon: "⚙" },
    ],
  },
];

function SidebarNav() {
  return (
    <nav className={styles.sidebarNav} aria-label="Navigation principale">
      {allNavSections.map((section) => (
        <div key={section.title} className={styles.navSection}>
          <span className={styles.navSectionTitle}>{section.title}</span>
          <ul className={styles.navSectionList}>
            {section.items.map(({ to, label, icon }) => (
              <li key={to}>
                <NavLink
                  to={to}
                  className={({ isActive }) =>
                    `${styles.navLink} ${isActive ? styles.navLinkActive : ""}`
                  }
                  end={to === "/"}
                >
                  <span className={styles.navIcon}>{icon}</span>
                  {label}
                </NavLink>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </nav>
  );
}

export function AppLayout() {
  const { user, logout } = useAuth();
  const location = useLocation();

  return (
    <div className={styles.root}>
      <header className={`${styles.header} safe-top`}>
        <div className={styles.headerInner}>
          <h1 className={styles.logo}>DentScope</h1>
          <div className={styles.user}>
            {user ? (
              <>
                <span className={styles.userName}>
                  {user.prenom} {user.nom}
                </span>
                <Button variant="ghost" size="sm" onClick={logout}>
                  Déconnexion
                </Button>
              </>
            ) : (
              <NavLink to="/login" className={styles.loginLink}>
                Connexion
              </NavLink>
            )}
          </div>
        </div>
      </header>

      <div className={styles.body}>
        <aside className={styles.sidebar}>
          <SidebarNav />
        </aside>

        <main className={styles.main}>
          <div className={styles.content}>
            <Outlet />
          </div>
        </main>
      </div>

      {/* Bottom nav mobile */}
      <nav className={`${styles.bottomNav} safe-bottom`} aria-label="Navigation principale">
        {mainNavItems.map(({ to, label, icon }) => {
          const isActive =
            to === "/"
              ? location.pathname === "/"
              : to === "/menu"
                ? location.pathname === "/menu"
                : location.pathname.startsWith(to);
          return (
            <NavLink
              key={to}
              to={to}
              className={`${styles.bottomNavLink} ${isActive ? styles.bottomNavLinkActive : ""}`}
              end={to === "/" || to === "/menu"}
            >
              <span className={styles.bottomNavIcon}>{icon}</span>
              <span className={styles.bottomNavLabel}>{label}</span>
            </NavLink>
          );
        })}
      </nav>
    </div>
  );
}
