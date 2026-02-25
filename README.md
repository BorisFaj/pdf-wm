# PDF Watermark

Script en Python para aplicar un logo como marca de agua a todos los PDF de una carpeta.

## Características

- Procesa todos los `.pdf` dentro de una carpeta (no recursivo).
- Aplica marca de agua en todas las páginas.
- Logo centrado con rotación configurable.
- Salida en carpeta separada para no modificar originales.
- CLI simple para ajustar opacidad, escala y rotación.

## Requisitos

- Python 3.10+
- Dependencias:

```bash
pip install -r requirements.txt
```

## Estructura esperada (local)

```text
resources/
  logo.png
  pdf/
    archivo1.pdf
    archivo2.pdf
```

La carpeta `resources/` se usa localmente y no es necesaria en el repo remoto.

## Uso rápido

Desde la raíz del proyecto:

```bash
python main.py
```

Esto toma PDFs de `resources/pdf` y genera salida en `resources/output`.

## Opciones

```bash
python main.py --help
```

Parámetros disponibles:

- `--input-dir`: carpeta de PDFs de entrada (default: `resources/pdf`)
- `--output-dir`: carpeta de salida (default: `resources/output`)
- `--logo`: ruta del logo (default: `resources/logo.png`)
- `--scale`: escala del logo (default: `0.35`)
- `--opacity`: opacidad entre `0.0` y `1.0` (default: `0.25`)
- `--rotation`: rotación en grados (default: `45`)
- `--overwrite-output`: sobrescribe archivos de salida existentes

## Ejemplos

```bash
python main.py --opacity 0.2 --scale 0.3 --rotation 35 --overwrite-output
```

```bash
python main.py --input-dir ./pdfs --output-dir ./output --logo ./logo.png
```

## Notas

- Si un archivo ya existe en salida, se omite salvo que uses `--overwrite-output`.
- Si un PDF falla, el script continúa con los demás y muestra un resumen final.
