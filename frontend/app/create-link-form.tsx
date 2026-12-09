"use client";

import { useActionState } from "react";
import { createLink, type CreateLinkState } from "./links";

const initialState: CreateLinkState = { short_url: null, error: null };

export function CreateLinkForm() {
  const [state, formAction, pending] = useActionState(createLink, initialState);

  return (
    <form action={formAction} className="form-grid">
      <label htmlFor="long_url">Long URL</label>
      <input
        id="long_url"
        name="long_url"
        type="url"
        placeholder="https://example.com/page"
        required
        autoComplete="off"
      />
      <button className="btn-primary" type="submit" disabled={pending}>
        Shorten
      </button>
      {state.error ? (
        <p className="form-error" role="alert">
          {state.error}
        </p>
      ) : null}
      {state.short_url ? <p className="short-url">{state.short_url}</p> : null}
    </form>
  );
}
