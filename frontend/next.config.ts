import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "export",           // ← LIGNE OBLIGATOIRE n°1
  trailingSlash: true,        // ← LIGNE OBLIGATOIRE n°2
  images: {
    unoptimized: true         // ← LIGNE OBLIGATOIRE n°3
  }
  // Tu peux remettre ici toutes tes autres options si tu en avais (ex: eslint, redirects, etc.)
};

export default nextConfig;