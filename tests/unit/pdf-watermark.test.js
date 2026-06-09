import { describe, expect, it } from 'vitest';
import { PDFDocument } from 'pdf-lib';
import { watermarkPdf } from '../../src/pdf-watermark.js';

const transparentPngBase64 =
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAFgwJ/l9f8WQAAAABJRU5ErkJggg==';

const makePdfFile = async (name = 'sample.pdf') => {
  const pdfDoc = await PDFDocument.create();
  pdfDoc.addPage([300, 420]);
  const bytes = await pdfDoc.save();
  return new File([bytes], name, { type: 'application/pdf' });
};

describe('watermarkPdf', () => {
  it('returns a valid PDF with the same page count', async () => {
    const pdfFile = await makePdfFile();
    const logoBytes = Uint8Array.from(atob(transparentPngBase64), (char) => char.charCodeAt(0)).buffer;
    const logoFile = new File([logoBytes], 'logo.png', { type: 'image/png' });

    const output = await watermarkPdf({
      pdfFile,
      logoBytes,
      logoFile,
      scale: 0.35,
      opacity: 0.25,
      rotation: 0,
    });

    const generatedPdf = await PDFDocument.load(output);
    expect(generatedPdf.getPageCount()).toBe(1);
    expect(output.byteLength).toBeGreaterThan(0);
  });
});
