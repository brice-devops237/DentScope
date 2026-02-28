/**
 * Tests du client API : erreurs, format des réponses.
 * fetch est mocké pour ne pas appeler le backend.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { api, setApiAuthCallbacks, type ApiError } from "./api";

const BASE = "/api/v1";

describe("api client", () => {
  beforeEach(() => {
    vi.stubGlobal("fetch", vi.fn());
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    setApiAuthCallbacks(null);
  });

  it("get: retourne les données JSON quand res.ok", async () => {
    (fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: true,
      text: () => Promise.resolve(JSON.stringify({ id: 1, name: "Test" })),
    });
    const data = await api.get<{ id: number; name: string }>("/test");
    expect(data).toEqual({ id: 1, name: "Test" });
    expect(fetch).toHaveBeenCalledWith(
      expect.stringContaining("/test"),
      expect.objectContaining({ method: "GET" })
    );
  });

  it("get: lance ApiError avec detail et status quand !res.ok", async () => {
    (fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: false,
      status: 404,
      statusText: "Not Found",
      text: () => Promise.resolve(JSON.stringify({ detail: "Ressource introuvable" })),
    });
    await expect(api.get("/test")).rejects.toMatchObject({
      status: 404,
      detail: "Ressource introuvable",
    } as ApiError);
  });

  it("post: envoie le body en JSON et Authorization si token fourni", async () => {
    (fetch as ReturnType<typeof vi.fn>).mockResolvedValueOnce({
      ok: true,
      text: () => Promise.resolve("{}"),
    });
    await api.post("/auth/login", { email: "a@b.c", password: "x" }, "token123");
    expect(fetch).toHaveBeenCalledWith(
      expect.stringContaining("/auth/login"),
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ email: "a@b.c", password: "x" }),
        headers: expect.objectContaining({
          Authorization: "Bearer token123",
          "Content-Type": "application/json",
        }),
      })
    );
  });
});
