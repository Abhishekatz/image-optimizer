/**
 * FormReady - UI Module
 * https://formready.in
 * 
 * Handles all UI updates and DOM manipulation.
 */

export class UI {
    constructor() {
        this.elements = {};
        this.cacheElements();
    }

    /**
     * Cache DOM element references for performance.
     */
    cacheElements() {
        this.elements = {
            // Settings
            modeSelect: document.getElementById('mode-select'),
            resizeSettings: document.getElementById('resize-settings'),
            compressSettings: document.getElementById('compress-settings'),
            expandSettings: document.getElementById('expand-settings'),

            // Resize inputs
            widthInput: document.getElementById('width-input'),
            heightInput: document.getElementById('height-input'),
            dpiInput: document.getElementById('dpi-input'),
            dpiGroup: document.getElementById('dpi-group'),
            maintainAspect: document.getElementById('maintain-aspect'),
            pixelEquivalent: document.getElementById('pixel-equivalent'),

            // Compression inputs
            targetSize: document.getElementById('target-size'),
            targetSizeValue: document.getElementById('target-size-value'),

            // Expand inputs
            expandSize: document.getElementById('expand-size'),
            expandSizeValue: document.getElementById('expand-size-value'),

            // Format
            formatSelect: document.getElementById('format-select'),

            // Upload
            uploadZone: document.getElementById('upload-zone'),
            fileInput: document.getElementById('file-input'),
            fileInfo: document.getElementById('file-info'),

            // Process
            processSection: document.getElementById('process-section'),
            processBtn: document.getElementById('process-btn'),

            // Preview
            previewSection: document.getElementById('preview-section'),
            originalPreview: document.getElementById('original-preview'),
            processedPreview: document.getElementById('processed-preview'),
            originalInfo: document.getElementById('original-info'),
            processedInfo: document.getElementById('processed-info'),
            sizeChange: document.getElementById('size-change'),

            // Download
            downloadSection: document.getElementById('download-section'),
            downloadBtn: document.getElementById('download-btn'),
            downloadFilename: document.getElementById('download-filename'),
            downloadSize: document.getElementById('download-size'),

            // Toast
            toastContainer: document.getElementById('toast-container'),

            // Footer
            currentYear: document.getElementById('current-year')
        };
    }

    /**
     * Initialize UI state.
     */
    init() {
        // Set current year in footer
        if (this.elements.currentYear) {
            this.elements.currentYear.textContent = new Date().getFullYear();
        }

        // Setup range input value displays
        this.setupRangeInputs();
    }

    /**
     * Setup range input value displays.
     */
    setupRangeInputs() {
        if (this.elements.targetSize) {
            this.elements.targetSize.addEventListener('input', (e) => {
                this.elements.targetSizeValue.textContent = e.target.value;
            });
        }

        if (this.elements.expandSize) {
            this.elements.expandSize.addEventListener('input', (e) => {
                // Check if we're in MB or KB mode
                const isMb = document.querySelector('input[name="expand-unit"][value="mb"]')?.checked;
                if (isMb) {
                    this.elements.expandSizeValue.textContent = `${e.target.value} MB`;
                } else {
                    this.elements.expandSizeValue.textContent = `${e.target.value} KB`;
                }
            });
        }
    }

    /**
     * Update settings panel visibility based on mode.
     * @param {string} mode - Current processing mode
     */
    updateSettingsVisibility(mode) {
        const { resizeSettings, compressSettings, expandSettings, formatSelect } = this.elements;

        // Hide all first
        resizeSettings?.classList.add('hidden');
        compressSettings?.classList.add('hidden');
        expandSettings?.classList.add('hidden');

        // Show based on mode
        switch (mode) {
            case 'compress':
                compressSettings?.classList.remove('hidden');
                formatSelect.value = 'JPEG';
                break;
            case 'expand':
                expandSettings?.classList.remove('hidden');
                formatSelect.value = 'PNG';
                break;
            case 'resize':
                resizeSettings?.classList.remove('hidden');
                break;
            case 'both':
                resizeSettings?.classList.remove('hidden');
                compressSettings?.classList.remove('hidden');
                formatSelect.value = 'JPEG';
                break;
        }
    }

    /**
     * Update DPI field visibility based on unit selection.
     * @param {string} unit - Selected unit (pixels, cm, inches)
     */
    updateDpiVisibility(unit) {
        if (unit === 'pixels') {
            this.elements.dpiGroup?.classList.add('hidden');
        } else {
            this.elements.dpiGroup?.classList.remove('hidden');
        }
    }

    /**
     * Update height input based on aspect ratio.
     * @param {number} width - Current width value
     * @param {number} aspectRatio - Image aspect ratio (height/width)
     * @param {boolean} maintainAspect - Whether to maintain aspect ratio
     */
    updateHeightFromAspect(width, aspectRatio, maintainAspect) {
        if (maintainAspect && aspectRatio) {
            const height = Math.round(width * aspectRatio);
            this.elements.heightInput.value = height;
            this.elements.heightInput.disabled = true;
        } else {
            this.elements.heightInput.disabled = false;
        }
    }

    /**
     * Show pixel equivalent for cm/inch inputs.
     * @param {number} widthPx - Width in pixels
     * @param {number} heightPx - Height in pixels
     */
    showPixelEquivalent(widthPx, heightPx) {
        if (this.elements.pixelEquivalent) {
            this.elements.pixelEquivalent.textContent = `📏 = ${widthPx} × ${heightPx} pixels`;
        }
    }

    /**
     * Show file info after upload.
     * @param {string} name - File name
     * @param {number} sizeKb - File size in KB
     */
    showFileInfo(name, sizeKb) {
        this.elements.fileInfo.innerHTML = `✅ Loaded: ${name} (${sizeKb.toFixed(1)} KB)`;
        this.elements.fileInfo.classList.remove('hidden');
        this.elements.processSection.classList.remove('hidden');
    }

    /**
     * Clear file info and hide related sections.
     */
    clearFileInfo() {
        this.elements.fileInfo.classList.add('hidden');
        this.elements.processSection.classList.add('hidden');
        this.elements.previewSection.classList.add('hidden');
        this.elements.downloadSection.classList.add('hidden');
    }

    /**
     * Show original image preview.
     * @param {string} src - Image source URL
     * @param {Object} info - Image info object
     */
    showOriginalPreview(src, info) {
        this.elements.originalPreview.src = src;
        this.elements.originalInfo.innerHTML = `
            <strong>Original</strong><br>
            • Dimensions: ${info.width} × ${info.height}px<br>
            • Size: ${info.sizeKb.toFixed(1)} KB
        `;
    }

    /**
     * Show processed image preview.
     * @param {string} src - Image source URL
     * @param {Object} metadata - Processing metadata
     * @param {number} originalSizeKb - Original file size in KB
     */
    showProcessedPreview(src, metadata, originalSizeKb) {
        this.elements.processedPreview.src = src;
        this.elements.previewSection.classList.remove('hidden');

        // Build info text
        let infoHtml = `<strong>Optimized</strong><br>`;
        infoHtml += `• Dimensions: ${metadata.width} × ${metadata.height}px<br>`;
        infoHtml += `• Size: ${metadata.actualKb.toFixed(1)} KB<br>`;

        if (metadata.quality) {
            infoHtml += `• Quality: ${metadata.quality}%<br>`;
        }
        if (metadata.method) {
            infoHtml += `• Method: ${metadata.method}<br>`;
        }
        infoHtml += `• Format: ${metadata.format}`;

        this.elements.processedInfo.innerHTML = infoHtml;

        // Show size change
        const changePercent = ((metadata.actualKb - originalSizeKb) / originalSizeKb * 100);

        if (changePercent < 0) {
            this.elements.sizeChange.className = 'size-change reduced';
            this.elements.sizeChange.textContent = `📉 Size reduced by ${Math.abs(changePercent).toFixed(1)}%`;
        } else if (changePercent > 0) {
            this.elements.sizeChange.className = 'size-change increased';
            this.elements.sizeChange.textContent = `📈 Size increased by ${changePercent.toFixed(1)}%`;
        }
    }

    /**
     * Setup download button.
     * @param {Blob} blob - The processed image blob
     * @param {string} filename - Download filename
     * @param {number} sizeKb - File size in KB
     */
    setupDownload(blob, filename, sizeKb) {
        this.elements.downloadSection.classList.remove('hidden');
        this.elements.downloadFilename.textContent = filename;

        if (sizeKb > 1024) {
            this.elements.downloadSize.textContent = `📦 ${(sizeKb / 1024).toFixed(2)} MB`;
        } else {
            this.elements.downloadSize.textContent = `📦 ${sizeKb.toFixed(1)} KB`;
        }

        // Create download link
        const url = URL.createObjectURL(blob);
        this.elements.downloadBtn.onclick = () => {
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
        };
    }

    /**
     * Show loading state on process button.
     * @param {boolean} loading - Whether to show loading state
     */
    setLoading(loading) {
        const btn = this.elements.processBtn;
        const text = btn.querySelector('.btn-text');
        const loader = btn.querySelector('.btn-loader');

        if (loading) {
            btn.disabled = true;
            text.textContent = 'Processing...';
            loader.classList.remove('hidden');
        } else {
            btn.disabled = false;
            text.textContent = '✨ Process Image';
            loader.classList.add('hidden');
        }
    }

    /**
     * Show toast notification.
     * @param {string} message - Toast message
     * @param {string} type - Toast type (success, error, warning)
     * @param {number} duration - Duration in milliseconds
     */
    showToast(message, type = 'success', duration = 3000) {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;

        this.elements.toastContainer.appendChild(toast);

        setTimeout(() => {
            toast.style.animation = 'fadeOut 0.3s ease-out forwards';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    }

    /**
     * Show error message.
     * @param {string} message - Error message
     */
    showError(message) {
        this.showToast(message, 'error', 5000);
    }

    /**
     * Show success message.
     * @param {string} message - Success message
     */
    showSuccess(message) {
        this.showToast(message, 'success');
    }

    /**
     * Show warning message.
     * @param {string} message - Warning message
     */
    showWarning(message) {
        this.showToast(message, 'warning', 4000);
    }
}

// Export singleton instance
export const ui = new UI();
