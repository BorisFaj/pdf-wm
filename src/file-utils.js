export const buildOutputName = (fileName) => {
  const baseName = fileName.replace(/\.pdf$/i, '');
  return `${baseName}-marca-de-agua.pdf`;
};

export const isPdfFile = (file) => file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf');

export const isLogoFile = (file) => {
  const mime = file.type.toLowerCase();
  const name = file.name.toLowerCase();
  return mime === 'image/png' || mime === 'image/jpeg' || /\.(png|jpe?g)$/.test(name);
};

export const getPdfSelectionLabel = (count) => {
  if (count === 0) {
    return 'Sin archivos seleccionados';
  }
  return `${count} archivo${count === 1 ? '' : 's'} seleccionado${count === 1 ? '' : 's'}`;
};

export const getPreviewTransform = (scalePercent, rotationDeg) => {
  const scale = Number(scalePercent) / 100;
  return `translate(-50%, -50%) rotate(${Number(rotationDeg)}deg) scale(${Math.max(0.35, scale * 1.55)})`;
};
