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
    return api ? [{ source: "/api/:path*", destination: `${api}/api/:path*` }] : [];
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
