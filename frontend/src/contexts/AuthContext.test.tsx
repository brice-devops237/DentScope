/**
 * Tests du contexte d'authentification : état initial, logout, enregistrement des callbacks API.
 */

import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { AuthProvider, useAuth } from "./AuthContext";

function TestConsumer() {
  const { user, isReady, logout } = useAuth();
  return (
    <div>
      <span data-testid="ready">{String(isReady)}</span>
      <span data-testid="user">{user ? user.email : "null"}</span>
      <button type="button" onClick={logout}>
        Logout
      </button>
    </div>
  );
}

describe("AuthContext", () => {
  const originalLocalStorage = window.localStorage;

  beforeEach(() => {
    Object.defineProperty(window, "localStorage", {
      value: {
        getItem: vi.fn(),
        setItem: vi.fn(),
        removeItem: vi.fn(),
        clear: vi.fn(),
        length: 0,
        key: vi.fn(),
      },
      writable: true,
    });
    (window.localStorage.getItem as ReturnType<typeof vi.fn>).mockReturnValue(null);
  });

  afterEach(() => {
    Object.defineProperty(window, "localStorage", { value: originalLocalStorage, writable: true });
  });

  it("expose isReady true et user null quand pas de token en storage", async () => {
    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>
    );
    await waitFor(() => {
      expect(screen.getByTestId("ready").textContent).toBe("true");
    });
    expect(screen.getByTestId("user").textContent).toBe("null");
  });

  it("logout appelle removeItem pour access et refresh", async () => {
    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>
    );
    await waitFor(() => {
      expect(screen.getByTestId("ready").textContent).toBe("true");
    });
    await userEvent.click(screen.getByRole("button", { name: /logout/i }));
    expect(window.localStorage.removeItem).toHaveBeenCalledWith("dentscope_access");
    expect(window.localStorage.removeItem).toHaveBeenCalledWith("dentscope_refresh");
  });
});
