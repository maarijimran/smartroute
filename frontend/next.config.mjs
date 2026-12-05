/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  output: "standalone", // Standalone build
  devIndicators: false,
  async redirects() {
    // Legacy settings redirects.
    return [
      { source: "/settings", destination: "/chat?settings=general", permanent: false },
      { source: "/settings/:tab(files|api|analytics|users|audit|policy|models)", destination: "/chat?settings=:tab", permanent: false },
      { source: "/documents", destination: "/chat?settings=files", permanent: false },
      { source: "/keys", destination: "/chat?settings=api", permanent: false },
      { source: "/analytics", destination: "/chat?settings=analytics", permanent: false },
      { source: "/admin/:tab(users|audit|policy|models)", destination: "/chat?settings=:tab", permanent: false },
    ];
  },
};

export default nextConfig;
