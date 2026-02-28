import styles from "./Spinner.module.css";

export type SpinnerSize = "sm" | "md" | "lg";

export interface SpinnerProps {
  size?: SpinnerSize;
  className?: string;
}

export function Spinner({ size = "md", className = "" }: SpinnerProps) {
  return (
    <span
      className={`${styles.spinner} ${styles[size]} ${className}`.trim()}
      role="status"
      aria-label="Chargement"
    />
  );
}

export default Spinner;
