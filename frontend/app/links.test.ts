import { afterEach, describe, expect, it, vi } from "vitest";

vi.mock("next/cache", () => ({
  revalidatePath: vi.fn(),
}));

import { createLink, listClicks, listLinks } from "./links";

const API_URL = "http://api.test:8000";

type RecordedCall = {
  url: string;
  method: string;
  body: string | null;
};

function requestUrl(input: RequestInfo | URL): string {
  if (typeof input === "string") {
    return input;
  }
  if (input instanceof URL) {
    return input.toString();
  }
  return input.url;
}

function isOneSegmentGet(url: string, method: string): boolean {
  const segments = new URL(url).pathname.split("/").filter(Boolean);
  return method === "GET" && segments.length === 1;
}

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

describe("link server actions", () => {
  it("calls API_URL/api/links and never requests a one-segment GET /{slug}", async () => {
    vi.stubEnv("API_URL", API_URL);
    const calls: RecordedCall[] = [];

    vi.stubGlobal(
      "fetch",
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = requestUrl(input);
        const method = (init?.method ?? "GET").toUpperCase();
        const body = typeof init?.body === "string" ? init.body : null;
        calls.push({ url, method, body });

        if (method === "POST" && url === `${API_URL}/api/links`) {
          return Response.json(
            {
              slug: "1",
              short_url: "localhost:8000/1",
              long_url: "https://example.com/a",
              click_count: 0,
              created_at: "2026-01-01T00:00:00Z",
              last_clicked_at: null,
            },
            { status: 201 },
          );
        }
        if (method === "GET" && url === `${API_URL}/api/links`) {
          return Response.json([
            {
              slug: "1",
              short_url: "localhost:8000/1",
              long_url: "https://example.com/a",
              click_count: 0,
              created_at: "2026-01-01T00:00:00Z",
              last_clicked_at: null,
            },
          ]);
        }
        if (method === "GET" && url === `${API_URL}/api/links/1/clicks`) {
          return Response.json([{ ip_address: "203.0.113.5", user_agent: "pytest-agent" }]);
        }
        return new Response("unexpected", { status: 500 });
      }),
    );

    const formData = new FormData();
    formData.set("long_url", "https://example.com/a");
    const created = await createLink({ short_url: null, error: null }, formData);
    const links = await listLinks();
    const clicks = await listClicks("1");

    expect(created).toEqual({ short_url: "localhost:8000/1", error: null });
    expect(links[0]?.short_url).toBe("localhost:8000/1");
    expect(clicks).toEqual([{ ip_address: "203.0.113.5", user_agent: "pytest-agent" }]);
    expect(calls).toEqual([
      {
        url: `${API_URL}/api/links`,
        method: "POST",
        body: JSON.stringify({ long_url: "https://example.com/a" }),
      },
      { url: `${API_URL}/api/links`, method: "GET", body: null },
      { url: `${API_URL}/api/links/1/clicks`, method: "GET", body: null },
    ]);
    for (const call of calls) {
      expect(call.url.startsWith(`${API_URL}/api/links`)).toBe(true);
      expect(isOneSegmentGet(call.url, call.method)).toBe(false);
    }
  });

  it("returns a clear error when create fails", async () => {
    vi.stubEnv("API_URL", API_URL);
    vi.stubGlobal(
      "fetch",
      vi.fn(async () =>
        Response.json({ detail: [{ msg: "URL scheme must be http or https" }] }, { status: 422 }),
      ),
    );

    const formData = new FormData();
    formData.set("long_url", "javascript:alert(1)");
    const result = await createLink({ short_url: null, error: null }, formData);

    expect(result.short_url).toBeNull();
    expect(result.error).toBe("URL scheme must be http or https");
  });
});
