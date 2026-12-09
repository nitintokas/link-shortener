import type { ReactNode } from "react";
import "./globals.css";

export const metadata = {
  title: "URL shortener",
  description: "Create a short link and review clicks.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
