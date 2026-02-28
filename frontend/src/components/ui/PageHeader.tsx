import { type HTMLAttributes } from "react";
import styles from "./PageHeader.module.css";

export interface PageHeaderProps extends HTMLAttributes<HTMLDivElement> {
  title: string;
  description?: string;
  action?: React.ReactNode;
}

export function PageHeader({ title, description, action, className = "", ...props }: PageHeaderProps) {
  return (
    <header className={`${styles.root} ${className}`.trim()} {...props}>
      <div className={styles.text}>
        <h1 className={styles.title}>{title}</h1>
        {description ? <p className={styles.description}>{description}</p> : null}
      </div>
      {action ? <div className={styles.action}>{action}</div> : null}
    </header>
  );
}

export default PageHeader;
