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
    ];
  },
};

export default nextConfig;
