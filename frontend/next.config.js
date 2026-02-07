/** @type {import('next').NextConfig} */
const nextConfig = {
  experimental: {
    serverComponentsExternalPackages: [],
  },
  webpack: (config, { isServer }) => {
    // Additional webpack configuration if needed
    return config;
  },
};

module.exports = nextConfig;