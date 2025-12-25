/**
 * FormReady - Main Application
 * https://formready.in
 * 
 * Main application controller.
 * Uses client-side image processing (can switch to server via processorFactory).
 */

import { getProcessor } from './processorFactory.js';
import { UI } from './ui.js';

class FormReadyApp {
    constructor() {
        this.processor = getProcessor();
        this.ui = new UI();

        // Application state
        this.state = {
            currentFile: null,
            originalImage: null,
            originalSizeKb: 0,
            aspectRatio: null,
            processedBlob: null,
            processedFilename: null
        };

        this.init();
    }

    /**
     * Initialize the application.
     */
    init() {
        this.ui.init();
        this.setupEventListeners();
        this.ui.updateSettingsVisibility('compress');
    }

    /**
     * Setup all event listeners.
     */
    setupEventListeners() {
        // Mode selection
        this.ui.elements.modeSelect?.addEventListener('change', (e) => {
            this.ui.updateSettingsVisibility(e.target.value);
        });

        // Unit selection for resize
        document.querySelectorAll('input[name="unit"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                this.ui.updateDpiVisibility(e.target.value);
                this.updatePixelEquivalent();
            });
        });

        // Width input change
        this.ui.elements.widthInput?.addEventListener('input', () => {
            this.updateHeightFromAspect();
            this.updatePixelEquivalent();
        });

        // Maintain aspect ratio checkbox
        this.ui.elements.maintainAspect?.addEventListener('change', () => {
            this.updateHeightFromAspect();
        });

        // DPI input change
        this.ui.elements.dpiInput?.addEventListener('input', () => {
            this.updatePixelEquivalent();
        });

        // Expand unit selection
        document.querySelectorAll('input[name="expand-unit"]').forEach(radio => {
            radio.addEventListener('change', (e) => {
                const slider = this.ui.elements.expandSize;
                const valueDisplay = this.ui.elements.expandSizeValue;
                if (e.target.value === 'mb') {
                    slider.min = 0.5;
                    slider.max = 10;
                    slider.step = 0.5;
                    slider.value = 1;
                    valueDisplay.textContent = '1 MB';
                } else {
                    slider.min = 50;
                    slider.max = 5000;
                    slider.step = 50;
                    slider.value = 200;
                    valueDisplay.textContent = '200';
                }
            });
        });

        // File upload - click
        this.ui.elements.uploadZone?.addEventListener('click', () => {
            this.ui.elements.fileInput?.click();
        });

        // File upload - file selected
        this.ui.elements.fileInput?.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                this.handleFileUpload(e.target.files[0]);
            }
        });

        // File upload - drag and drop
        this.ui.elements.uploadZone?.addEventListener('dragover', (e) => {
            e.preventDefault();
            this.ui.elements.uploadZone.classList.add('drag-over');
        });

        this.ui.elements.uploadZone?.addEventListener('dragleave', () => {
            this.ui.elements.uploadZone.classList.remove('drag-over');
        });

        this.ui.elements.uploadZone?.addEventListener('drop', (e) => {
            e.preventDefault();
            this.ui.elements.uploadZone.classList.remove('drag-over');

            if (e.dataTransfer.files.length > 0) {
                this.handleFileUpload(e.dataTransfer.files[0]);
            }
        });

        // Process button
        this.ui.elements.processBtn?.addEventListener('click', () => {
            this.processImage();
        });
    }

    /**
     * Handle file upload.
     * @param {File} file - The uploaded file
     */
    handleFileUpload(file) {
        // Validate file type
        const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/webp'];
        if (!allowedTypes.includes(file.type)) {
            this.ui.showError('Please upload a valid image (PNG, JPG, JPEG, or WEBP)');
            return;
        }

        // Validate file size (10MB max)
        const maxSizeMb = 10;
        if (file.size > maxSizeMb * 1024 * 1024) {
            this.ui.showError(`File size exceeds ${maxSizeMb}MB limit`);
            return;
        }

        // Store file
        this.state.currentFile = file;
        this.state.originalSizeKb = file.size / 1024;

        // Show file info
        this.ui.showFileInfo(file.name, this.state.originalSizeKb);

        // Load image to get dimensions
        const reader = new FileReader();
        reader.onload = (e) => {
            const img = new Image();
            img.onload = () => {
                this.state.originalImage = img;
                this.state.aspectRatio = img.height / img.width;

                // Update height based on aspect ratio
                this.updateHeightFromAspect();

                // Show original preview
                this.ui.showOriginalPreview(e.target.result, {
                    width: img.width,
                    height: img.height,
                    sizeKb: this.state.originalSizeKb
                });
            };
            img.src = e.target.result;
        };
        reader.readAsDataURL(file);

        // Clear previous results
        this.ui.elements.previewSection?.classList.add('hidden');
        this.ui.elements.downloadSection?.classList.add('hidden');
    }

    /**
     * Update height input based on aspect ratio.
     */
    updateHeightFromAspect() {
        if (!this.state.aspectRatio) return;

        const width = parseInt(this.ui.elements.widthInput?.value || 800);
        const maintainAspect = this.ui.elements.maintainAspect?.checked;

        this.ui.updateHeightFromAspect(width, this.state.aspectRatio, maintainAspect);
    }

    /**
     * Update pixel equivalent display for cm/inch units.
     */
    updatePixelEquivalent() {
        const unit = document.querySelector('input[name="unit"]:checked')?.value;
        if (unit === 'pixels') {
            if (this.ui.elements.pixelEquivalent) {
                this.ui.elements.pixelEquivalent.textContent = '';
            }
            return;
        }

        const dpi = parseInt(this.ui.elements.dpiInput?.value || 300);
        const width = parseFloat(this.ui.elements.widthInput?.value || 0);
        const height = parseFloat(this.ui.elements.heightInput?.value || 0);

        let widthPx, heightPx;

        if (unit === 'cm') {
            widthPx = Math.round(width * dpi / 2.54);
            heightPx = Math.round(height * dpi / 2.54);
        } else { // inches
            widthPx = Math.round(width * dpi);
            heightPx = Math.round(height * dpi);
        }

        this.ui.showPixelEquivalent(widthPx, heightPx);
    }

    /**
     * Get current configuration from UI.
     * @returns {Object} Configuration object
     */
    getConfig() {
        const mode = this.ui.elements.modeSelect?.value || 'compress';
        const format = this.ui.elements.formatSelect?.value || 'JPEG';
        const config = { format };

        // Resize settings
        if (mode === 'resize' || mode === 'both') {
            const unit = document.querySelector('input[name="unit"]:checked')?.value || 'pixels';
            const dpi = parseInt(this.ui.elements.dpiInput?.value || 300);
            let width = parseFloat(this.ui.elements.widthInput?.value || 800);
            let height = parseFloat(this.ui.elements.heightInput?.value || 600);

            // Convert to pixels if needed
            if (unit === 'cm') {
                width = Math.round(width * dpi / 2.54);
                height = Math.round(height * dpi / 2.54);
            } else if (unit === 'inches') {
                width = Math.round(width * dpi);
                height = Math.round(height * dpi);
            }

            config.width = width;
            config.height = height;
            config.maintain_aspect = this.ui.elements.maintainAspect?.checked ?? true;
        }

        // Compression settings
        if (mode === 'compress' || mode === 'both') {
            config.target_kb = parseInt(this.ui.elements.targetSize?.value || 100);
        }

        // Expand settings
        if (mode === 'expand') {
            const expandUnit = document.querySelector('input[name="expand-unit"]:checked')?.value || 'kb';
            let expandValue = parseFloat(this.ui.elements.expandSize?.value || 200);

            if (expandUnit === 'mb') {
                expandValue *= 1024; // Convert to KB
            }

            config.expand_target_kb = expandValue;
        }

        return config;
    }

    /**
     * Process the uploaded image.
     */
    async processImage() {
        if (!this.state.currentFile) {
            this.ui.showError('Please upload an image first');
            return;
        }

        const mode = this.ui.elements.modeSelect?.value || 'compress';
        const config = this.getConfig();

        this.ui.setLoading(true);

        try {
            // Use the processor (client-side or server-side based on config)
            const { blob, metadata } = await this.processor.process(
                this.state.currentFile,
                mode,
                config
            );

            // Store for download
            this.state.processedBlob = blob;

            // Generate filename
            const originalName = this.state.currentFile.name;
            const baseName = originalName.substring(0, originalName.lastIndexOf('.')) || originalName;
            const suffix = mode === 'compress' ? '_compressed' :
                mode === 'expand' ? '_expanded' :
                    mode === 'resize' ? '_resized' : '_optimized';
            const ext = config.format.toLowerCase();
            this.state.processedFilename = `${baseName}${suffix}.${ext}`;

            // Create object URL for preview
            const previewUrl = URL.createObjectURL(blob);

            // Show preview
            this.ui.showProcessedPreview(previewUrl, metadata, this.state.originalSizeKb);

            // Setup download
            this.ui.setupDownload(blob, this.state.processedFilename, metadata.actualKb);

            // Show success or warning
            if (metadata.warning) {
                this.ui.showWarning(metadata.warning);
            } else {
                this.ui.showSuccess('Image processed successfully!');
            }

        } catch (error) {
            console.error('Processing error:', error);
            this.ui.showError(error.message || 'Failed to process image');
        } finally {
            this.ui.setLoading(false);
        }
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.app = new FormReadyApp();
});
