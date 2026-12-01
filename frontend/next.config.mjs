/** Desarrollo local: el proxy conecta con la API en loopback. */
const backend = process.env.PORTIQ_LOCAL_BACKEND || 'http://127.0.0.1:8000';
if (!/^http:\/\/127\.0\.0\.1:\d{2,5}$/.test(backend)) {
  throw new Error('PORTIQ_LOCAL_BACKEND debe ser una URL loopback local con puerto.');
}
const nextConfig = {
  distDir: process.env.PORTIQ_PRUEBA === '1' ? '.next-transferencia' : '.next',
  trailingSlash: true,
  async rewrites() {
    return [{ source: '/api/:path*', destination: `${backend}/api/:path*/` }];
  },
};
export default nextConfig;
