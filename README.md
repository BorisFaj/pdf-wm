# PDF Watermark

App web para aplicar un logo como marca de agua a PDFs directamente desde el navegador.

## Caracteristicas

- Procesa uno o varios archivos `.pdf`.
- Aplica la marca de agua en todas las paginas.
- Permite ajustar escala, opacidad y rotacion.
- Funciona como app web: abre la pagina, selecciona tus archivos y genera las descargas desde el navegador.
- Lista descargas individuales para cada PDF generado.
- Lista para desplegar gratis en Cloudflare Pages.

## Limitaciones

- La app web solo soporta PDFs.
- Para documentos Word (`.doc/.docx`), convierte primero el documento a PDF.
- PDFs muy grandes pueden depender de la memoria disponible en el navegador.

## Desarrollo Local

Requisitos:

- Node.js 20+
- npm

Instala dependencias:

```bash
npm install
```

Arranca el entorno local:

```bash
npm run dev
```

Genera la build de produccion:

```bash
npm run build
```

Previsualiza la build:

```bash
npm run preview
```

## Tests

Ejecuta tests unitarios:

```bash
npm run test
```

Ejecuta tests end-to-end con Playwright:

```bash
npm run test:e2e
```

Ejecuta la verificacion completa:

```bash
npm run check
```

La CI de GitHub Actions ejecuta `npm ci`, instala Chromium para Playwright y lanza build, tests unitarios y tests e2e en cada push y pull request.

## Despliegue En Cloudflare Pages

Opcion recomendada con repo conectado:

- Framework preset: `Vite`
- Build command: `npm run build`
- Output directory: `dist`

Despliegue manual con Wrangler:

```bash
npm run deploy
```

Si es la primera vez, Wrangler pedira autenticarte con Cloudflare y seleccionar o crear el proyecto de Pages.

## Uso

1. Selecciona uno o varios PDFs.
2. Selecciona un logo PNG o JPG.
3. Ajusta escala, opacidad y rotacion.
4. Pulsa `Generar PDFs`.
5. Descarga los PDFs generados.
