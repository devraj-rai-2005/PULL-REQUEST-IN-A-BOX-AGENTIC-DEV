import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "PR-in-a-Box | Autonomous Multi-Agent Feature Builder",
  description: "End-to-end autonomous coding agent team powered by Microsoft AutoGen and Docker sandboxes.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="bg-background text-gray-100 antialiased min-h-screen">
        {children}
      </body>
    </html>
  );
}