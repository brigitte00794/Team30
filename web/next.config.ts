import type { NextConfig } from "next";

// Adresse du back FastAPI (variable API_URL dans Vercel). Le navigateur appelle toujours /api, sur le même site.
const api = process.env.API_URL?.replace(/\/+$/, "");

const nextConfig: NextConfig = {
  /* config options here */
  experimental: {
    agentFeedback: true,
  },
  // Toujours définie, pour que les exemples soient retirés du site quand elle ne vaut pas "1".
  env: { NEXT_PUBLIC_MOCKS: process.env.NEXT_PUBLIC_MOCKS ?? "" },
  cacheComponents: true,
  partialPrefetching: true,
  async rewrites() {
    // Seulement les routes utiles aux écrans : les routes techniques ne sont pas exposées sur le site.
    const routes = ["techniciens", "exemples", "bons", "file", "decisions", "direction", "export"];
    // Deux règles par route : avec « :path* » seul, Vercel appelle « /api/bons/ » (barre en trop) et le back refuse.
    return api
      ? routes.flatMap((r) => [
          { source: `/api/${r}`, destination: `${api}/api/${r}` },
          { source: `/api/${r}/:path+`, destination: `${api}/api/${r}/:path+` },
        ])
      : [];
  },
  poweredByHeader: false,
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "Permissions-Policy", value: "microphone=(self), camera=(), geolocation=()" },
          { key: "Content-Security-Policy", value: "frame-ancestors 'none'; base-uri 'self'; form-action 'self'; object-src 'none'" },
        ],
      },
    ];
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
