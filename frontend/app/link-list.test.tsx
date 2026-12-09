import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { LinkList } from "./link-list";

describe("link list", () => {
  it("shows click_count and last_clicked_at, and Not yet clicked when last click is null", () => {
    render(
      <LinkList
        links={[
          {
            slug: "1",
            short_url: "localhost:8000/1",
            long_url: "https://example.com/a",
            click_count: 3,
            created_at: "2026-01-01T00:00:00Z",
            last_clicked_at: "2026-02-01T12:00:00Z",
          },
          {
            slug: "2",
            short_url: "localhost:8000/2",
            long_url: "https://example.com/b",
            click_count: 0,
            created_at: "2026-01-02T00:00:00Z",
            last_clicked_at: null,
          },
        ]}
      />,
    );

    expect(screen.getByText("3")).toBeTruthy();
    expect(screen.getByText("2026-02-01T12:00:00Z")).toBeTruthy();
    expect(screen.getByText("0")).toBeTruthy();
    expect(screen.getByText("Not yet clicked")).toBeTruthy();
    expect(screen.getByRole("link", { name: "localhost:8000/1" })).toHaveProperty(
      "href",
      expect.stringMatching(/\/links\/1$/),
    );
  });
});
