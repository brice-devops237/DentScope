import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { authApi, setApiAuthCallbacks, type UserResponse } from "../services/api";

const STORAGE_ACCESS = "dentscope_access";
const STORAGE_REFRESH = "dentscope_refresh";

interface AuthState {
  user: UserResponse | null;
  accessToken: string | null;
  isReady: boolean;
}

interface AuthContextValue extends AuthState {
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  getToken: () => string | null;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>({
    user: null,
    accessToken: null,
    isReady: false,
  });

  const getToken = useCallback(() => {
    return localStorage.getItem(STORAGE_ACCESS);
  }, []);

  const loadUser = useCallback(async (token: string) => {
    try {
      const user = await authApi.me(token);
      setState((s) => ({ ...s, user, accessToken: token, isReady: true }));
    } catch {
      localStorage.removeItem(STORAGE_ACCESS);
      localStorage.removeItem(STORAGE_REFRESH);
      setState((s) => ({ ...s, user: null, accessToken: null, isReady: true }));
    }
  }, []);

  useEffect(() => {
    const access = localStorage.getItem(STORAGE_ACCESS);
    if (access) {
      loadUser(access);
    } else {
      setState((s) => ({ ...s, isReady: true }));
    }
  }, [loadUser]);

  const login = useCallback(
    async (email: string, password: string) => {
      const res = await authApi.login(email, password);
      localStorage.setItem(STORAGE_ACCESS, res.access_token);
      localStorage.setItem(STORAGE_REFRESH, res.refresh_token);
      await loadUser(res.access_token);
    },
    [loadUser]
  );

  const logout = useCallback(() => {
    localStorage.removeItem(STORAGE_ACCESS);
    localStorage.removeItem(STORAGE_REFRESH);
    setState({ user: null, accessToken: null, isReady: true });
  }, []);

  useEffect(() => {
    setApiAuthCallbacks({
      getToken: () => localStorage.getItem(STORAGE_ACCESS),
      getRefreshToken: () => localStorage.getItem(STORAGE_REFRESH),
      setTokens: (access: string, refresh: string) => {
        localStorage.setItem(STORAGE_ACCESS, access);
        localStorage.setItem(STORAGE_REFRESH, refresh);
        setState((s) => ({ ...s, accessToken: access }));
      },
      onSessionExpired: logout,
    });
    return () => setApiAuthCallbacks(null);
  }, [logout]);

  const value = useMemo<AuthContextValue>(
    () => ({
      ...state,
      login,
      logout,
      getToken,
    }),
    [state, login, logout, getToken]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
