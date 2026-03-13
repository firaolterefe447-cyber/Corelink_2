/** @type {import('next').NextConfig} */
const nextConfig = {
  async rewrites() {
    // Auto-detect environment and set API destination
    const isProduction = process.env.NODE_ENV === 'production';
    const isVercel = process.env.VERCEL === '1';
    
    // Production: Use production Django backend
    // Local: Use local Django backend
    const apiDestination = isProduction || isVercel
      ? (process.env.NEXT_PUBLIC_API_URL || 'https://corelink.et/api') + '/:path*'
      : 'http://127.0.0.1:8000/api/:path*';

    return [
      {
        source: '/api/:path*',
        destination: apiDestination,
      },
    ];
  },
  images: {
    domains: [
      'localhost', 
      '127.0.0.1',
      'corelink.et',
      'www.corelink.et',
      // Add your production domain here
    ],
    remotePatterns: [
      {
        protocol: 'https',
        hostname: 'corelink.et',
      },
      {
        protocol: 'http',
        hostname: '127.0.0.1',
        port: '8000',
      },
    ],
  },
  // Environment-specific settings
  env: {
    // These are available at build time and runtime
    CUSTOM_KEY: process.env.CUSTOM_KEY,
  },
  // Enable React strict mode for development
  reactStrictMode: process.env.NODE_ENV === 'development',
  // Disable powered by header in production
  poweredByHeader: process.env.NODE_ENV === 'development',
};

module.exports = nextConfig;
