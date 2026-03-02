from __future__ import annotations

import argparse
import io
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas


@dataclass(frozen=True)
class WatermarkConfig:
    input_dir: Path
    output_dir: Path
    logo_path: Path
    scale: float
    opacity: float
    rotation_deg: float
    overwrite_output: bool
    only_docs: bool
    office_bin: str | None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Aplica un logo como marca de agua a PDFs y documentos Word de una carpeta."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        required=True,
        help="Carpeta de entrada (recursiva) con archivos .pdf/.doc/.docx.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("resources/output"),
        help="Carpeta de salida para PDFs procesados.",
    )
    parser.add_argument(
        "--logo",
        type=Path,
        default=Path("resources/logo.png"),
        help="Ruta del logo a usar como marca de agua.",
    )
    parser.add_argument(
        "--scale",
        type=float,
        default=0.35,
        help="Escala del logo respecto a su tamaño original (ej: 0.35).",
    )
    parser.add_argument(
        "--opacity",
        type=float,
        default=0.25,
        help="Opacidad de la marca (0.0 a 1.0).",
    )
    parser.add_argument(
        "--rotation",
        type=float,
        default=45.0,
        help="Rotación del logo en grados.",
    )
    parser.add_argument(
        "--overwrite-output",
        action="store_true",
        help="Sobrescribe archivos en salida si ya existen.",
    )
    parser.add_argument(
        "--only-docs",
        action="store_true",
        help="Procesa solo archivos .doc/.docx (omite PDFs).",
    )
    parser.add_argument(
        "--office-bin",
        type=str,
        default=None,
        help="Ruta o comando de LibreOffice/soffice para convertir DOC/DOCX a PDF.",
    )
    return parser.parse_args()


def build_config(args: argparse.Namespace) -> WatermarkConfig:
    if not args.input_dir.exists() or not args.input_dir.is_dir():
        raise ValueError(f"La carpeta de entrada no existe o no es válida: {args.input_dir}")

    if not args.logo.exists() or not args.logo.is_file():
        raise ValueError(f"El logo no existe o no es un archivo válido: {args.logo}")

    if args.scale <= 0:
        raise ValueError("--scale debe ser mayor que 0")

    if not 0 <= args.opacity <= 1:
        raise ValueError("--opacity debe estar entre 0 y 1")

    return WatermarkConfig(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        logo_path=args.logo,
        scale=args.scale,
        opacity=args.opacity,
        rotation_deg=args.rotation,
        overwrite_output=args.overwrite_output,
        only_docs=args.only_docs,
        office_bin=args.office_bin,
    )


def find_input_files(input_dir: Path, only_docs: bool = False) -> list[Path]:
    allowed_suffixes = {".doc", ".docx"} if only_docs else {".pdf", ".doc", ".docx"}
    return sorted(
        path
        for path in input_dir.rglob("*")
        if path.is_file() and path.suffix.lower() in allowed_suffixes
    )


def build_output_pdf_path(input_file: Path, input_dir: Path, output_dir: Path) -> Path:
    relative_path = input_file.relative_to(input_dir)
    return output_dir / relative_path.with_suffix(".pdf")


def filter_files_outside_dir(files: list[Path], excluded_dir: Path | None) -> list[Path]:
    if excluded_dir is None:
        return files
    excluded_dir_resolved = excluded_dir.resolve()
    return [path for path in files if not path.resolve().is_relative_to(excluded_dir_resolved)]


def resolve_office_converter(preferred_bin: str | None = None) -> str | None:
    if preferred_bin:
        # Permite comando en PATH o ruta absoluta/relativa.
        if shutil.which(preferred_bin):
            return preferred_bin
        preferred_path = Path(preferred_bin)
        if preferred_path.exists() and os.access(preferred_path, os.X_OK):
            return str(preferred_path)

    candidates = [
        shutil.which("soffice"),
        shutil.which("libreoffice"),
        "/usr/bin/soffice",
        "/usr/bin/libreoffice",
        "/snap/bin/libreoffice",
        "/opt/libreoffice/program/soffice",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
    ]
    for candidate in candidates:
        if not candidate:
            continue
        candidate_path = Path(candidate)
        if candidate_path.exists() and os.access(candidate_path, os.X_OK):
            return str(candidate_path)
    return None


def convert_word_to_pdf_temp(input_doc: Path, temp_dir: Path, preferred_bin: str | None = None) -> Path:
    converter = resolve_office_converter(preferred_bin=preferred_bin)
    if converter is None:
        raise RuntimeError(
            "No se encontro LibreOffice (soffice/libreoffice). "
            "Instalalo o indica el ejecutable con --office-bin."
        )

    command = [
        converter,
        "--headless",
        "--convert-to",
        "pdf",
        "--outdir",
        str(temp_dir),
        str(input_doc),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    output_pdf = temp_dir / f"{input_doc.stem}.pdf"
    if result.returncode != 0 or not output_pdf.exists():
        stderr = result.stderr.strip() or result.stdout.strip() or "error desconocido"
        raise RuntimeError(f"No se pudo convertir '{input_doc.name}' a PDF: {stderr}")

    return output_pdf


def create_watermark_page(
    image: ImageReader,
    page_width: float,
    page_height: float,
    scale: float,
    opacity: float,
    rotation_deg: float,
) -> PdfReader:
    packet = io.BytesIO()
    c = canvas.Canvas(packet, pagesize=(page_width, page_height))

    img_width, img_height = image.getSize()
    img_width *= scale
    img_height *= scale

    x = (page_width - img_width) / 2
    y = (page_height - img_height) / 2

    c.saveState()
    c.translate(x + img_width / 2, y + img_height / 2)
    c.rotate(rotation_deg)
    c.translate(-img_width / 2, -img_height / 2)

    c.setFillAlpha(opacity)
    c.drawImage(image, 0, 0, width=img_width, height=img_height, mask="auto")

    c.restoreState()
    c.save()

    packet.seek(0)
    return PdfReader(packet)


def apply_watermark_to_pdf(input_pdf: Path, output_pdf: Path, config: WatermarkConfig, image: ImageReader) -> None:
    reader = PdfReader(str(input_pdf))
    writer = PdfWriter()

    for page in reader.pages:
        # Normaliza /Rotate para que la marca siga el eje visual real de la página.
        if hasattr(page, "transfer_rotation_to_content"):
            page.transfer_rotation_to_content()

        width = float(page.mediabox.width)
        height = float(page.mediabox.height)

        watermark_pdf = create_watermark_page(
            image=image,
            page_width=width,
            page_height=height,
            scale=config.scale,
            opacity=config.opacity,
            rotation_deg=config.rotation_deg,
        )
        watermark_page = watermark_pdf.pages[0]

        page.merge_page(watermark_page)
        writer.add_page(page)

    with output_pdf.open("wb") as file_obj:
        writer.write(file_obj)


def process_directory(config: WatermarkConfig) -> int:
    config.output_dir.mkdir(parents=True, exist_ok=True)
    input_files = find_input_files(config.input_dir, only_docs=config.only_docs)
    excluded_dir: Path | None = None
    input_dir_resolved = config.input_dir.resolve()
    output_dir_resolved = config.output_dir.resolve()
    if output_dir_resolved.is_relative_to(input_dir_resolved):
        excluded_dir = output_dir_resolved
    input_files = filter_files_outside_dir(input_files, excluded_dir=excluded_dir)

    if not input_files:
        if config.only_docs:
            print(f"No se encontraron archivos .doc/.docx en: {config.input_dir}")
        else:
            print(f"No se encontraron archivos .pdf/.doc/.docx en: {config.input_dir}")
        return 0

    image = ImageReader(str(config.logo_path))
    success = 0
    failures = 0
    skipped = 0

    for input_file in input_files:
        output_pdf = build_output_pdf_path(input_file, config.input_dir, config.output_dir)
        output_pdf.parent.mkdir(parents=True, exist_ok=True)

        if output_pdf.exists() and not config.overwrite_output:
            skipped += 1
            print(
                f"[SKIP] {input_file}: ya existe en salida. Usa --overwrite-output para reemplazar."
            )
            continue

        source_pdf = input_file
        temp_dir: tempfile.TemporaryDirectory[str] | None = None
        try:
            if input_file.suffix.lower() in {".doc", ".docx"}:
                temp_dir = tempfile.TemporaryDirectory()
                source_pdf = convert_word_to_pdf_temp(
                    input_file,
                    Path(temp_dir.name),
                    preferred_bin=config.office_bin,
                )

            apply_watermark_to_pdf(source_pdf, output_pdf, config, image)
            success += 1
            print(f"[OK] {input_file} -> {output_pdf}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"[ERROR] {input_file}: {exc}")
        finally:
            if temp_dir is not None:
                temp_dir.cleanup()

    print("\nResumen")
    print(f"- Procesados correctamente: {success}")
    print(f"- Fallidos: {failures}")
    print(f"- Omitidos: {skipped}")
    print(f"- Salida: {config.output_dir}")

    return 1 if failures else 0


def main() -> int:
    try:
        args = parse_args()
        config = build_config(args)
    except ValueError as exc:
        print(f"Error de configuración: {exc}")
        return 2

    return process_directory(config)


if __name__ == "__main__":
    sys.exit(main())
