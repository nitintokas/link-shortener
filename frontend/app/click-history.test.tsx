import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ClickHistory } from "./click-history";

describe("click history", () => {
  it("renders ip_address and user_agent for each click", () => {
    render(
      <ClickHistory
        clicks={[
          { ip_address: "203.0.113.5", user_agent: "pytest-agent" },
          { ip_address: "198.51.100.8", user_agent: "Mozilla/5.0" },
        ]}
      />,
    );

    expect(screen.getByText("203.0.113.5")).toBeTruthy();
    expect(screen.getByText("pytest-agent")).toBeTruthy();
    expect(screen.getByText("198.51.100.8")).toBeTruthy();
    expect(screen.getByText("Mozilla/5.0")).toBeTruthy();
  });
});
