/** @type {import('next').NextConfig} */
const nextConfig = {
  images: { unoptimized: true }, // product images come from many hosts; we use plain <img>
};
export default nextConfig;
