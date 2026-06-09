import { describe, expect, it } from 'vitest';
import { buildOutputName, getPdfSelectionLabel, getPreviewTransform, isLogoFile, isPdfFile } from '../../src/file-utils.js';

const file = (name, type = '') => new File(['x'], name, { type });

describe('file utils', () => {
  it('builds output names from PDF file names', () => {
    expect(buildOutputName('documento.pdf')).toBe('documento-marca-de-agua.pdf');
    expect(buildOutputName('DOCUMENTO.PDF')).toBe('DOCUMENTO-marca-de-agua.pdf');
  });

  it('detects PDF files by mime type or extension', () => {
    expect(isPdfFile(file('contrato.bin', 'application/pdf'))).toBe(true);
    expect(isPdfFile(file('contrato.pdf'))).toBe(true);
    expect(isPdfFile(file('contrato.txt', 'text/plain'))).toBe(false);
  });

  it('detects logo files by mime type or extension', () => {
    expect(isLogoFile(file('logo.bin', 'image/png'))).toBe(true);
    expect(isLogoFile(file('logo.bin', 'image/jpeg'))).toBe(true);
    expect(isLogoFile(file('logo.PNG'))).toBe(true);
    expect(isLogoFile(file('logo.jpeg'))).toBe(true);
    expect(isLogoFile(file('logo.svg', 'image/svg+xml'))).toBe(false);
  });

  it('formats PDF selection labels', () => {
    expect(getPdfSelectionLabel(0)).toBe('Sin archivos seleccionados');
    expect(getPdfSelectionLabel(1)).toBe('1 archivo seleccionado');
    expect(getPdfSelectionLabel(2)).toBe('2 archivos seleccionados');
  });

  it('creates preview transform from scale and rotation', () => {
    expect(getPreviewTransform(35, 0)).toBe('translate(-50%, -50%) rotate(0deg) scale(0.5425)');
    expect(getPreviewTransform(5, -45)).toBe('translate(-50%, -50%) rotate(-45deg) scale(0.35)');
  });
});
