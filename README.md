# PDF Watermark

Script en Python para aplicar un logo como marca de agua a archivos PDF y documentos Word.

## Características

- Procesa recursivamente archivos `.pdf`, `.doc` y `.docx`.
- Aplica marca de agua en todas las páginas.
- Convierte `.doc/.docx` a PDF temporalmente y marca el PDF sin modificar el Word original.
- Logo centrado con rotación configurable.
- Salida en carpeta separada preservando estructura de subdirectorios.
- CLI simple para ajustar opacidad, escala y rotación.

## Requisitos

- Python 3.10+
- Dependencias de Python:

```bash
pip install -r requirements.txt
```

## Estructura esperada (local)

```text
resources/
  logo.png
  documentos/
    archivo1.pdf
    carpeta_a/
      contrato.docx
    carpeta_b/
      memo.doc
    archivo2.pdf
```

La carpeta `resources/` se usa localmente y no es necesaria en el repo remoto.

## Uso rápido

Desde la raíz del proyecto:

```bash
python main.py --input-dir resources/documentos
```

Esto procesa archivos dentro de `resources/documentos` (incluyendo subdirectorios) y genera salida en `resources/output`.

## Opciones

```bash
python main.py --help
```

Parámetros disponibles:

- `--input-dir` (requerido): carpeta de entrada recursiva con `.pdf/.doc/.docx`
- `--output-dir`: carpeta de salida (default: `resources/output`)
- `--logo`: ruta del logo (default: `resources/logo.png`)
- `--scale`: escala del logo (default: `0.35`)
- `--opacity`: opacidad entre `0.0` y `1.0` (default: `0.25`)
- `--rotation`: rotación en grados (default: `45`)
- `--overwrite-output`: sobrescribe archivos de salida existentes
- `--only-docs`: procesa solo `.doc/.docx` (omite PDFs)
- `--office-bin`: ruta/comando de LibreOffice si no está en `PATH`

## Ejemplos

```bash
python main.py --input-dir ./documentos --opacity 0.2 --scale 0.3 --rotation 35 --overwrite-output
```

```bash
python main.py --input-dir ./documentos --output-dir ./output --logo ./logo.png
```

```bash
python main.py --input-dir ./resources --output-dir ./output --only-docs --office-bin /usr/bin/libreoffice --overwrite-output
```

## Notas

- Si un archivo ya existe en salida, se omite salvo que uses `--overwrite-output`.
- Si un archivo falla, el script continúa con los demás y muestra un resumen final.
Además, para convertir `.doc/.docx` necesitas LibreOffice instalado y accesible como `soffice` o `libreoffice`.
- Si `--output-dir` cae dentro de `--input-dir`, el script ignora automáticamente esa subcarpeta de salida para no reprocesar resultados.
