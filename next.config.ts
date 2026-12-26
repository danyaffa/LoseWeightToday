import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "images.squarespace-cdn.com",
      },
      {
        protocol: "https",
        hostname: "weight-loss-shakes.goherbalife.com",
      },
    ],
  },
  async redirects() {
    return [
      {
        // Owner decision (26 Dec 2026): the retired page's address now forwards
        // visitors to the Australian Programmes catalogue. Temporary (307) so it
        // can be changed later without browsers caching it permanently.
        source: "/herbalife-products-australia",
        destination: "https://weight-loss-shakes.goherbalife.com/Catalog/Categories/ProductsList/en-AU/699",
        permanent: false,
      },
      // Old pre-restructure slugs still crawled by Google (flagged as 404s in
      // Search Console, 26 Dec 2026) - sent to their modern equivalents so any
      // remaining links/bookmarks land somewhere real instead of a dead end.
      { source: "/herbalife-weight-management", destination: "/herbalife-weight-management-programs", permanent: true },
      { source: "/herbalife-programs", destination: "/herbalife-weight-management-programs", permanent: true },
      { source: "/herbalife-daily-nutrition", destination: "/herbalife-daily-nutrition-australia", permanent: true },
      { source: "/hebalife-supplements", destination: "/vitamins-and-supplements-australia", permanent: true },
      { source: "/shop", destination: "/#products", permanent: true },
      { source: "/blog", destination: "/recipes", permanent: true },
      // Leftover Squarespace-era URLs (pre-Next.js site), still crawled by
      // Google as 404s (Search Console, 26 Dec 2026).
      { source: "/home", destination: "/", permanent: true },
      {
        source: "/products/herbalife-formula-1-select-nutritional-shake-mix-natural-vanilla-750g",
        destination: "/herbalife-formula-1-shakes-australia",
        permanent: true,
      },
    ];
  },
};

export default nextConfig;
