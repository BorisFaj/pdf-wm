from __future__ import annotations

import argparse
import io
import math
import sys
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
    logo_tilt_deg: float
    overwrite_output: bool


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Aplica un logo como marca de agua a todos los PDFs de una carpeta."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path("resources/pdf"),
        help="Carpeta con PDFs de entrada (solo nivel actual, no recursivo).",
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

    logo_tilt_deg = estimate_logo_tilt_deg(args.logo)

    return WatermarkConfig(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        logo_path=args.logo,
        scale=args.scale,
        opacity=args.opacity,
        rotation_deg=args.rotation,
        logo_tilt_deg=logo_tilt_deg,
        overwrite_output=args.overwrite_output,
    )


def estimate_logo_tilt_deg(logo_path: Path, alpha_threshold: int = 10) -> float:
    try:
        from PIL import Image
    except Exception:  # noqa: BLE001
        return 0.0

    with Image.open(logo_path).convert("RGBA") as image:
        pixels = image.load()
        width, height = image.size

        n = 0.0
        sx = sy = sxx = syy = sxy = 0.0

        for y in range(height):
            for x in range(width):
                if pixels[x, y][3] > alpha_threshold:
                    n += 1
                    sx += x
                    sy += y
                    sxx += x * x
                    syy += y * y
                    sxy += x * y

    if n < 2:
        return 0.0

    mean_x = sx / n
    mean_y = sy / n
    mu20 = sxx / n - mean_x * mean_x
    mu02 = syy / n - mean_y * mean_y
    mu11 = sxy / n - mean_x * mean_y

    trace = mu20 + mu02
    det = mu20 * mu02 - mu11 * mu11
    disc = max((trace * trace) / 4 - det, 0.0)
    lambda1 = trace / 2 + math.sqrt(disc)
    lambda2 = trace / 2 - math.sqrt(disc)

    if lambda1 <= 0 or lambda2 <= 0:
        return 0.0

    # Evita compensar logos casi simétricos donde el ángulo no es confiable.
    if (lambda1 / lambda2) < 1.2:
        return 0.0

    angle_deg = math.degrees(0.5 * math.atan2(2 * mu11, mu20 - mu02))
    if abs(angle_deg) > 45:
        return 0.0

    return angle_deg


def find_pdf_files(input_dir: Path) -> list[Path]:
    return sorted(path for path in input_dir.iterdir() if path.is_file() and path.suffix.lower() == ".pdf")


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
    effective_rotation = config.rotation_deg - config.logo_tilt_deg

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
            rotation_deg=effective_rotation,
        )
        watermark_page = watermark_pdf.pages[0]

        page.merge_page(watermark_page)
        writer.add_page(page)

    with output_pdf.open("wb") as file_obj:
        writer.write(file_obj)


def process_directory(config: WatermarkConfig) -> int:
    config.output_dir.mkdir(parents=True, exist_ok=True)
    pdf_files = find_pdf_files(config.input_dir)

    if not pdf_files:
        print(f"No se encontraron PDFs en: {config.input_dir}")
        return 0

    image = ImageReader(str(config.logo_path))
    effective_rotation = config.rotation_deg - config.logo_tilt_deg

    if abs(config.logo_tilt_deg) > 0.01:
        print(
            f"Compensación automática de inclinación del logo: {config.logo_tilt_deg:+.2f}° "
            f"(rotación efectiva aplicada: {effective_rotation:+.2f}°)"
        )

    success = 0
    failures = 0

    for input_pdf in pdf_files:
        output_pdf = config.output_dir / input_pdf.name

        if output_pdf.exists() and not config.overwrite_output:
            print(
                f"[SKIP] {input_pdf.name}: ya existe en salida. Usa --overwrite-output para reemplazar."
            )
            continue

        try:
            apply_watermark_to_pdf(input_pdf, output_pdf, config, image)
            success += 1
            print(f"[OK] {input_pdf.name} -> {output_pdf}")
        except Exception as exc:  # noqa: BLE001
            failures += 1
            print(f"[ERROR] {input_pdf.name}: {exc}")

    print("\nResumen")
    print(f"- Procesados correctamente: {success}")
    print(f"- Fallidos: {failures}")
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
