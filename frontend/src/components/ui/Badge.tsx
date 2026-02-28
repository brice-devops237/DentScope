import { type HTMLAttributes } from "react";
import styles from "./Badge.module.css";

export type BadgeVariant = "default" | "success" | "warning" | "error" | "primary";

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: BadgeVariant;
  children: React.ReactNode;
}

export function Badge({ variant = "default", className = "", children, ...props }: BadgeProps) {
  return (
    <span
      className={`${styles.badge} ${styles[variant]} ${className}`.trim()}
      {...props}
    >
      {children}
    </span>
  );
}

export default Badge;
