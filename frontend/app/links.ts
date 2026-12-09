"use server";

import { revalidatePath } from "next/cache";

export type LinkRecord = {
  slug: string;
  short_url: string;
  long_url: string;
  click_count: number;
  created_at: string;
  last_clicked_at: string | null;
};

export type ClickRecord = {
  ip_address: string;
  user_agent: string;
};

export type CreateLinkState = {
  short_url: string | null;
  error: string | null;
};

function apiBase(): string {
  const base = process.env.API_URL;
  if (!base) {
    throw new Error("API_URL is not set");
  }
  return base.replace(/\/$/, "");
}

async function errorMessage(response: Response, fallback: string): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown };
    if (typeof body.detail === "string" && body.detail.trim()) {
      return body.detail;
    }
    if (Array.isArray(body.detail)) {
      const messages = body.detail
        .map((item) => {
          if (item && typeof item === "object" && "msg" in item && typeof item.msg === "string") {
            return item.msg;
          }
          return null;
        })
        .filter((msg): msg is string => Boolean(msg));
      if (messages.length > 0) {
        return messages.join(" ");
      }
    }
  } catch {
    // The API did not return JSON.
  }
  return `${fallback} (${response.status}).`;
}

export async function createLink(
  _previous: CreateLinkState,
  formData: FormData,
): Promise<CreateLinkState> {
  const longUrl = String(formData.get("long_url") ?? "").trim();
  if (!longUrl) {
    return { short_url: null, error: "Enter a long URL." };
  }

  let response: Response;
  try {
    response = await fetch(`${apiBase()}/api/links`, {
      method: "POST",
      headers: {
        Accept: "application/json",
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ long_url: longUrl }),
      cache: "no-store",
    });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Could not reach the API.";
    return { short_url: null, error: message };
  }

  if (!response.ok) {
    return { short_url: null, error: await errorMessage(response, "Could not create the short link") };
  }

  try {
    const link = (await response.json()) as LinkRecord;
    if (!link.short_url) {
      return { short_url: null, error: "The API did not return a short link." };
    }
    revalidatePath("/");
    return { short_url: link.short_url, error: null };
  } catch {
    return { short_url: null, error: "The API returned an unreadable response." };
  }
}

export async function listLinks(): Promise<LinkRecord[]> {
  let response: Response;
  try {
    response = await fetch(`${apiBase()}/api/links`, {
      method: "GET",
      headers: { Accept: "application/json" },
      cache: "no-store",
    });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Could not reach the API.";
    throw new Error(message);
  }

  if (!response.ok) {
    throw new Error(await errorMessage(response, "Could not load links"));
  }

  let links: unknown;
  try {
    links = await response.json();
  } catch {
    throw new Error("Could not load links.");
  }
  if (!Array.isArray(links)) {
    throw new Error("Could not load links.");
  }
  return links as LinkRecord[];
}

export async function listClicks(slug: string): Promise<ClickRecord[]> {
  let response: Response;
  try {
    response = await fetch(`${apiBase()}/api/links/${encodeURIComponent(slug)}/clicks`, {
      method: "GET",
      headers: { Accept: "application/json" },
      cache: "no-store",
    });
  } catch (error) {
    const message = error instanceof Error ? error.message : "Could not reach the API.";
    throw new Error(message);
  }

  if (!response.ok) {
    throw new Error(await errorMessage(response, "Could not load click history"));
  }

  let clicks: unknown;
  try {
    clicks = await response.json();
  } catch {
    throw new Error("Could not load click history.");
  }
  if (!Array.isArray(clicks)) {
    throw new Error("Could not load click history.");
  }
  return clicks as ClickRecord[];
}
