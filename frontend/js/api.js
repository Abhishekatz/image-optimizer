/**
 * FormReady - API Module
 * https://formready.in
 * 
 * Handles all communication with the backend API.
 */

export class API {
    constructor() {
        // Use relative URL for same-origin requests
        this.baseUrl = '/api';
    }

    /**
     * Process image with the specified mode and configuration.
     * @param {File} file - The image file to process
     * @param {string} mode - Processing mode (compress, expand, resize, both)
     * @param {Object} config - Configuration options
     * @returns {Promise<Object>} - Processing result with image blob
     */
    async processImage(file, mode, config) {
        const formData = new FormData();
        formData.append('image', file);
        formData.append('mode', mode);
        formData.append('config', JSON.stringify(config));

        const response = await fetch(`${this.baseUrl}/process`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Processing failed');
        }

        // Get the processed image as blob
        const blob = await response.blob();
        
        // Get metadata from headers
        const metadata = {
            actualKb: parseFloat(response.headers.get('X-Actual-Size-KB') || '0'),
            quality: parseInt(response.headers.get('X-Quality') || '0'),
            method: response.headers.get('X-Method') || '',
            format: response.headers.get('X-Format') || 'JPEG',
            width: parseInt(response.headers.get('X-Width') || '0'),
            height: parseInt(response.headers.get('X-Height') || '0'),
            warning: response.headers.get('X-Warning') || ''
        };

        return { blob, metadata };
    }

    /**
     * Compress image to target size.
     * @param {File} file - The image file
     * @param {number} targetKb - Target file size in KB
     * @param {string} format - Output format (JPEG, PNG, WEBP)
     */
    async compress(file, targetKb, format = 'JPEG') {
        return this.processImage(file, 'compress', { 
            target_kb: targetKb, 
            format 
        });
    }

    /**
     * Expand image to minimum size.
     * @param {File} file - The image file
     * @param {number} targetKb - Minimum file size in KB
     * @param {string} format - Output format
     */
    async expand(file, targetKb, format = 'PNG') {
        return this.processImage(file, 'expand', { 
            expand_target_kb: targetKb, 
            format 
        });
    }

    /**
     * Resize image to specified dimensions.
     * @param {File} file - The image file
     * @param {number} width - Target width in pixels
     * @param {number} height - Target height in pixels (optional if maintaining aspect)
     * @param {boolean} maintainAspect - Whether to maintain aspect ratio
     * @param {string} format - Output format
     */
    async resize(file, width, height, maintainAspect = true, format = 'PNG') {
        return this.processImage(file, 'resize', { 
            width, 
            height, 
            maintain_aspect: maintainAspect,
            format 
        });
    }

    /**
     * Resize and compress image.
     * @param {File} file - The image file
     * @param {Object} config - Full configuration object
     */
    async resizeAndCompress(file, config) {
        return this.processImage(file, 'both', config);
    }

    /**
     * Health check endpoint.
     */
    async healthCheck() {
        const response = await fetch(`${this.baseUrl}/health`);
        return response.json();
    }
}

// Export singleton instance
export const api = new API();
