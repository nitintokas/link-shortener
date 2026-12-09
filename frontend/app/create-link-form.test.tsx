import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { CreateLinkForm } from "./create-link-form";
import { createLink } from "./links";

vi.mock("./links", () => ({
  createLink: vi.fn(async () => ({
    short_url: "localhost:8000/1",
    error: null,
  })),
}));

afterEach(() => {
  cleanup();
});

describe("create link form", () => {
  it("renders the short_url from a successful action result", async () => {
    const user = userEvent.setup();
    render(<CreateLinkForm />);

    expect(screen.queryByText("localhost:8000/1")).toBeNull();

    await user.type(screen.getByLabelText(/long url/i), "https://example.com/a");
    await user.click(screen.getByRole("button", { name: /shorten/i }));

    expect(await screen.findByText("localhost:8000/1")).toBeTruthy();
  });

  it("shows a clear error when the action fails", async () => {
    vi.mocked(createLink).mockResolvedValueOnce({
      short_url: null,
      error: "URL scheme must be http or https",
    });
    const user = userEvent.setup();
    render(<CreateLinkForm />);

    await user.type(screen.getByLabelText(/long url/i), "https://example.com/a");
    await user.click(screen.getByRole("button", { name: /shorten/i }));

    expect((await screen.findByRole("alert")).textContent).toBe(
      "URL scheme must be http or https",
    );
  });
});
