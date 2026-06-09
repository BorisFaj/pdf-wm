import { expect, test } from '@playwright/test';
import { PDFDocument } from 'pdf-lib';

const transparentPngBase64 =
  'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAFgwJ/l9f8WQAAAABJRU5ErkJggg==';

const makePdfBuffer = async () => {
  const pdfDoc = await PDFDocument.create();
  pdfDoc.addPage([300, 420]);
  return Buffer.from(await pdfDoc.save());
};

const makeLogoBuffer = () => Buffer.from(transparentPngBase64, 'base64');

test('generates downloads for multiple PDFs', async ({ page }) => {
  await page.goto('/');

  await expect(page.getByRole('heading', { name: 'Añade marcas de agua a tus PDFs' })).toBeVisible();
  await expect(page.getByText('Sin archivos seleccionados')).toBeVisible();

  const pdfBuffer = await makePdfBuffer();
  await page.locator('#pdf-files').setInputFiles([
    { name: 'contrato.pdf', mimeType: 'application/pdf', buffer: pdfBuffer },
    { name: 'nomina.pdf', mimeType: 'application/pdf', buffer: pdfBuffer },
  ]);

  await expect(page.getByText('2 archivos seleccionados')).toBeVisible();

  await page.locator('#logo-file').setInputFiles({
    name: 'logo.png',
    mimeType: 'image/png',
    buffer: makeLogoBuffer(),
  });

  await expect(page.getByText('logo.png')).toBeVisible();

  await page.locator('#scale').fill('50');
  await page.locator('#opacity').fill('40');
  await page.locator('#rotation').fill('15');

  await page.getByRole('button', { name: 'Generar PDFs' }).click();

  await expect(page.getByText('Listo. Tus PDFs ya están preparados.')).toBeVisible({ timeout: 10000 });
  await expect(page.getByRole('link', { name: 'Descargar' })).toHaveCount(2);
  await expect(page.locator('.result-meta').filter({ hasText: 'contrato-marca-de-agua.pdf' })).toBeVisible();
  await expect(page.locator('.result-meta').filter({ hasText: 'nomina-marca-de-agua.pdf' })).toBeVisible();
});

test('shows validation errors for missing files', async ({ page }) => {
  await page.goto('/');

  await page.getByRole('button', { name: 'Generar PDFs' }).click();
  await expect(page.getByText('Selecciona al menos un PDF.')).toBeVisible();

  await page.locator('#pdf-files').setInputFiles({
    name: 'contrato.pdf',
    mimeType: 'application/pdf',
    buffer: await makePdfBuffer(),
  });

  await page.getByRole('button', { name: 'Generar PDFs' }).click();
  await expect(page.getByText('Selecciona un logo PNG o JPG.')).toBeVisible();
});

test('removes the selected logo', async ({ page }) => {
  await page.goto('/');

  await page.locator('#logo-file').setInputFiles({
    name: 'logo.png',
    mimeType: 'image/png',
    buffer: makeLogoBuffer(),
  });

  await expect(page.getByText('logo.png')).toBeVisible();
  await page.getByRole('button', { name: 'Quitar logo' }).click();
  await expect(page.getByText('logo.png')).toBeHidden();
});
