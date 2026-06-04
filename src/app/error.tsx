'use client';

export default function Error({ error, reset }: { error: Error; reset: () => void }) {
  return (
    <div style={{ padding: '2rem', color: 'black', backgroundColor: 'white', minHeight: '100vh' }}>
      <h1 style={{ color: 'red', fontSize: '2rem', marginBottom: '1rem' }}>¡Ocurrió un error en la interfaz!</h1>
      <p style={{ marginBottom: '1rem' }}>Por favor, envíame el siguiente texto rojo para poder repararlo inmediatamente:</p>
      <pre style={{ backgroundColor: '#fee', padding: '1rem', border: '1px solid red', whiteSpace: 'pre-wrap', fontFamily: 'monospace' }}>
        {error.message}
        {"\n\n"}
        {error.stack}
      </pre>
      <button 
        onClick={() => reset()}
        style={{ marginTop: '2rem', padding: '10px 20px', background: 'blue', color: 'white', border: 'none', borderRadius: '5px' }}
      >
        Intentar recargar
      </button>
    </div>
  );
}
