import { PDFDocument, degrees } from 'pdf-lib';

export const getImageEmbedder = (pdfDoc, logoFile) => {
  const mime = logoFile.type.toLowerCase();
  const name = logoFile.name.toLowerCase();

  if (mime === 'image/png' || name.endsWith('.png')) {
    return pdfDoc.embedPng.bind(pdfDoc);
  }

  if (mime === 'image/jpeg' || name.endsWith('.jpg') || name.endsWith('.jpeg')) {
    return pdfDoc.embedJpg.bind(pdfDoc);
  }

  throw new Error('El logo debe ser PNG o JPG.');
};

export const watermarkPdf = async ({ pdfFile, logoBytes, logoFile, scale, opacity, rotation }) => {
  const pdfBytes = await pdfFile.arrayBuffer();
  const pdfDoc = await PDFDocument.load(pdfBytes);
  const embedImage = getImageEmbedder(pdfDoc, logoFile);
  const logoImage = await embedImage(logoBytes);
  const logoRatio = logoImage.width / logoImage.height;

  for (const page of pdfDoc.getPages()) {
    const { width, height } = page.getSize();
    const maxLogoWidth = width * scale;
    const maxLogoHeight = height * scale;
    let logoWidth = maxLogoWidth;
    let logoHeight = logoWidth / logoRatio;

    if (logoHeight > maxLogoHeight) {
      logoHeight = maxLogoHeight;
      logoWidth = logoHeight * logoRatio;
    }

    const radians = (rotation * Math.PI) / 180;
    const rotatedCenterOffsetX = (logoWidth * Math.cos(radians) - logoHeight * Math.sin(radians)) / 2;
    const rotatedCenterOffsetY = (logoWidth * Math.sin(radians) + logoHeight * Math.cos(radians)) / 2;

    page.drawImage(logoImage, {
      x: width / 2 - rotatedCenterOffsetX,
      y: height / 2 - rotatedCenterOffsetY,
      width: logoWidth,
      height: logoHeight,
      opacity,
      rotate: degrees(rotation),
    });
  }

  return pdfDoc.save();
};
