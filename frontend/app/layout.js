import './styles.css';

export const metadata = {
  title: 'PortIQ | Inteligencia portuaria',
  description: 'Contexto portuario y herramientas para planear operaciones de transporte.',
};

export default function RootLayout({ children }) {
  return <html lang="es-MX"><body>{children}</body></html>;
}
