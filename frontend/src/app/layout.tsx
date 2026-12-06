import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Proof — Startup Founder Outreach",
  description: "Discover Indian startups, rank founder matches, and send fact-checked outreach.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
