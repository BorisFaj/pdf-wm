import { buildOutputName, getPdfSelectionLabel, getPreviewTransform, isLogoFile, isPdfFile } from './file-utils.js';
import { watermarkPdf } from './pdf-watermark.js';
import './styles.css';

const form = document.querySelector('#watermark-form');
const pdfInput = document.querySelector('#pdf-files');
const logoInput = document.querySelector('#logo-file');
const scaleInput = document.querySelector('#scale');
const opacityInput = document.querySelector('#opacity');
const rotationInput = document.querySelector('#rotation');
const scaleValue = document.querySelector('#scale-value');
const opacityValue = document.querySelector('#opacity-value');
const rotationValue = document.querySelector('#rotation-value');
const statusBox = document.querySelector('#status');
const resultsBox = document.querySelector('#results');
const generateButton = document.querySelector('#generate-button');
const dropZones = document.querySelectorAll('[data-drop-zone]');
const pdfState = document.querySelector('#pdf-state');
const logoFileRow = document.querySelector('#logo-file-row');
const logoThumb = document.querySelector('#logo-thumb');
const logoFileName = document.querySelector('#logo-file-name');
const removeLogoButton = document.querySelector('#remove-logo');
const previewLogos = document.querySelectorAll('.preview-logo');
const previewPlaceholders = document.querySelectorAll('.preview-placeholder');

let logoPreviewUrl = null;

const revokeLogoPreview = () => {
  if (logoPreviewUrl) {
    URL.revokeObjectURL(logoPreviewUrl);
    logoPreviewUrl = null;
  }
};

const updateRangeLabels = () => {
  scaleValue.value = `${scaleInput.value}%`;
  opacityValue.value = `${opacityInput.value}%`;
  rotationValue.value = `${rotationInput.value}°`;
};

const updatePreview = () => {
  const scale = Number(scaleInput.value) / 100;
  const opacity = Number(opacityInput.value) / 100;
  const rotation = Number(rotationInput.value);
  const transform = getPreviewTransform(scaleInput.value, rotation);

  for (const logo of previewLogos) {
    logo.style.opacity = String(opacity);
    logo.style.transform = transform;
  }

  for (const placeholder of previewPlaceholders) {
    placeholder.style.opacity = String(Math.max(0.12, opacity * 0.65));
    placeholder.style.transform = transform;
  }
};

const setStatus = (message, variant = 'info') => {
  statusBox.textContent = message;
  statusBox.dataset.variant = variant;
};

const clearDownloads = () => {
  for (const link of resultsBox.querySelectorAll('a')) {
    URL.revokeObjectURL(link.href);
  }
  resultsBox.replaceChildren();
};

const updatePdfState = () => {
  const count = pdfInput.files.length;
  pdfState.textContent = getPdfSelectionLabel(count);
  pdfState.dataset.variant = count === 0 ? 'empty' : 'success';
};

const updateLogoState = () => {
  const logoFile = logoInput.files[0];

  revokeLogoPreview();

  if (!logoFile) {
    logoFileRow.hidden = true;
    logoThumb.removeAttribute('src');
    logoFileName.textContent = '';

    for (const logo of previewLogos) {
      logo.hidden = true;
      logo.removeAttribute('src');
    }
    for (const placeholder of previewPlaceholders) {
      placeholder.hidden = false;
    }
    updatePreview();
    return;
  }

  logoPreviewUrl = URL.createObjectURL(logoFile);
  logoFileName.textContent = logoFile.name;
  logoThumb.src = logoPreviewUrl;
  logoFileRow.hidden = false;

  for (const logo of previewLogos) {
    logo.src = logoPreviewUrl;
    logo.hidden = false;
  }
  for (const placeholder of previewPlaceholders) {
    placeholder.hidden = true;
  }
  updatePreview();
};

const assignFiles = (input, files) => {
  const transfer = new DataTransfer();
  for (const file of files) {
    transfer.items.add(file);
  }
  input.files = transfer.files;
  input.dispatchEvent(new Event('change', { bubbles: true }));
};

const clearFileInput = (input) => {
  input.value = '';
  input.dispatchEvent(new Event('change', { bubbles: true }));
};

const setupDropZone = (zone) => {
  const input = zone.querySelector('input[type="file"]');
  const target = zone.dataset.dropZone;

  zone.addEventListener('dragover', (event) => {
    event.preventDefault();
    zone.classList.add('is-dragging');
  });

  zone.addEventListener('dragleave', (event) => {
    if (!zone.contains(event.relatedTarget)) {
      zone.classList.remove('is-dragging');
    }
  });

  zone.addEventListener('drop', (event) => {
    event.preventDefault();
    zone.classList.remove('is-dragging');

    const droppedFiles = [...event.dataTransfer.files];
    const validFiles = target === 'pdfs' ? droppedFiles.filter(isPdfFile) : droppedFiles.filter(isLogoFile).slice(0, 1);

    if (validFiles.length === 0) {
      setStatus(target === 'pdfs' ? 'Arrastra archivos PDF válidos.' : 'Arrastra un logo PNG o JPG válido.', 'error');
      return;
    }

    assignFiles(input, validFiles);
    setStatus('');
  });
};

const addDownload = (fileName, pdfBytes) => {
  const blob = new Blob([pdfBytes], { type: 'application/pdf' });
  const url = URL.createObjectURL(blob);
  const item = document.createElement('article');
  item.className = 'result-item';

  const icon = document.createElement('span');
  icon.className = 'result-icon';
  icon.textContent = 'PDF';

  const meta = document.createElement('div');
  meta.className = 'result-meta';

  const name = document.createElement('strong');
  name.textContent = fileName;

  const detail = document.createElement('small');
  detail.textContent = 'PDF · generado hace unos segundos';

  const link = document.createElement('a');
  link.href = url;
  link.download = fileName;
  link.className = 'download-link';
  link.textContent = 'Descargar';

  meta.append(name, detail);
  item.append(icon, meta, link);
  resultsBox.append(item);
};

const handleSubmit = async (event) => {
  event.preventDefault();
  clearDownloads();

  const pdfFiles = [...pdfInput.files];
  const logoFile = logoInput.files[0];

  if (pdfFiles.length === 0) {
    setStatus('Selecciona al menos un PDF.', 'error');
    return;
  }

  if (!logoFile) {
    setStatus('Selecciona un logo PNG o JPG.', 'error');
    return;
  }

  generateButton.disabled = true;
  generateButton.textContent = 'Generando...';
  setStatus(`Procesando ${pdfFiles.length} PDF${pdfFiles.length === 1 ? '' : 's'}...`);

  try {
    const logoBytes = await logoFile.arrayBuffer();
    const scale = Number(scaleInput.value) / 100;
    const opacity = Number(opacityInput.value) / 100;
    const rotation = Number(rotationInput.value);

    for (const [index, pdfFile] of pdfFiles.entries()) {
      setStatus(`Procesando ${index + 1} de ${pdfFiles.length}: ${pdfFile.name}`);
      const markedPdf = await watermarkPdf({ pdfFile, logoBytes, logoFile, scale, opacity, rotation });
      addDownload(buildOutputName(pdfFile.name), markedPdf);
    }

    setStatus('Listo. Tus PDFs ya están preparados.', 'success');
  } catch (error) {
    setStatus(error instanceof Error ? error.message : 'No se pudo generar la marca de agua.', 'error');
  } finally {
    generateButton.disabled = false;
    generateButton.textContent = 'Generar PDFs';
  }
};

for (const input of [scaleInput, opacityInput, rotationInput]) {
  input.addEventListener('input', () => {
    updateRangeLabels();
    updatePreview();
  });
}

for (const zone of dropZones) {
  setupDropZone(zone);
}

pdfInput.addEventListener('change', updatePdfState);
logoInput.addEventListener('change', updateLogoState);
removeLogoButton.addEventListener('click', () => clearFileInput(logoInput));
form.addEventListener('submit', handleSubmit);

updateRangeLabels();
updatePdfState();
updateLogoState();
