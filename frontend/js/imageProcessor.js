/**
 * FormReady - Image Processor (Client-Side)
 * https://formready.in
 * 
 * Pure JavaScript image processing using Canvas API.
 * Designed for easy backend migration when needed.
 */

/**
 * ImageProcessor class handles all image processing operations client-side.
 * 
 * Architecture Note:
 * This class can be swapped with a ServerProcessor class in the future
 * that makes API calls instead of using Canvas. Both would implement
 * the same interface: compress(), resize(), expand(), process()
 */
export class ImageProcessor {
    constructor() {
        this.canvas = document.createElement('canvas');
        this.ctx = this.canvas.getContext('2d');
    }

    /**
     * Load an image file into an HTMLImageElement.
     * @param {File} file - The image file
     * @returns {Promise<HTMLImageElement>}
     */
    async loadImage(file) {
        return new Promise((resolve, reject) => {
            const img = new Image();
            img.onload = () => resolve(img);
            img.onerror = reject;
            img.src = URL.createObjectURL(file);
        });
    }

    /**
     * Process image based on mode and configuration.
     * This is the main entry point - same interface as a future ServerProcessor.
     * 
     * @param {File} file - The image file
     * @param {string} mode - Processing mode: 'compress', 'expand', 'resize', 'both'
     * @param {Object} config - Configuration options
     * @returns {Promise<{blob: Blob, metadata: Object}>}
     */
    async process(file, mode, config) {
        const img = await this.loadImage(file);

        let result;

        switch (mode) {
            case 'compress':
                result = await this.compress(img, config);
                break;
            case 'expand':
                result = await this.expand(img, config);
                break;
            case 'resize':
                result = await this.resize(img, config);
                break;
            case 'both':
                result = await this.resizeAndCompress(img, config);
                break;
            default:
                throw new Error(`Invalid mode: ${mode}`);
        }

        // Clean up object URL
        URL.revokeObjectURL(img.src);

        return result;
    }

    /**
     * Compress image to target file size.
     * Uses binary search on quality parameter, with downscaling fallback.
     * 
     * LIMITATIONS (Canvas API):
     * - Quality parameter only works for JPEG and WEBP (not PNG)
     * - Minimum file size depends on image dimensions
     * - Very small targets (<10KB) may require significant downscaling
     * 
     * @param {HTMLImageElement} img - The loaded image
     * @param {Object} config - { target_kb, format }
     * @returns {Promise<{blob: Blob, metadata: Object}>}
     */
    async compress(img, config) {
        const targetKb = config.target_kb || 100;
        const format = this.getFormat(config.format || 'JPEG');
        const targetBytes = targetKb * 1024;

        // First, render at max quality to check current size
        this.canvas.width = img.width;
        this.canvas.height = img.height;
        this.ctx.imageSmoothingEnabled = true;
        this.ctx.imageSmoothingQuality = 'high';
        this.ctx.drawImage(img, 0, 0, img.width, img.height);

        // Check if image is ALREADY smaller than target at max quality
        const maxQualityBlob = await this.canvasToBlob(format, 0.95);
        const originalKb = maxQualityBlob.size / 1024;

        if (maxQualityBlob.size <= targetBytes) {
            // Image is already smaller than target - no compression needed!
            const message = `Image is already ${originalKb.toFixed(1)}KB (smaller than target ${targetKb}KB). Saved at maximum quality.`;
            return {
                blob: maxQualityBlob,
                metadata: {
                    width: img.width,
                    height: img.height,
                    actualKb: originalKb,
                    format: format.split('/')[1].toUpperCase(),
                    quality: 95,
                    method: 'No compression needed',
                    warning: message
                }
            };
        }

        // Current dimensions (may be scaled down)
        let currentWidth = img.width;
        let currentHeight = img.height;
        let scale = 1.0;
        const minScale = 0.1; // Don't go below 10% of original size
        this.ctx.imageSmoothingEnabled = true;
        this.ctx.imageSmoothingQuality = 'high';
        this.ctx.drawImage(img, 0, 0, currentWidth, currentHeight);

        // Try to achieve target size with quality + scaling
        let bestBlob = null;
        let bestQuality = 95;
        let warning = '';

        // Outer loop: try different scales if quality alone doesn't work
        while (scale >= minScale) {
            // Update canvas size for current scale
            currentWidth = Math.round(img.width * scale);
            currentHeight = Math.round(img.height * scale);

            if (currentWidth < 10 || currentHeight < 10) break;

            this.canvas.width = currentWidth;
            this.canvas.height = currentHeight;
            this.ctx.imageSmoothingEnabled = true;
            this.ctx.imageSmoothingQuality = 'high';
            this.ctx.drawImage(img, 0, 0, currentWidth, currentHeight);

            // Binary search for optimal quality at this scale
            let minQuality = 0.05;
            let maxQuality = 0.95;
            let iterations = 0;
            const maxIterations = 12;

            // Try max quality first at this scale
            let blob = await this.canvasToBlob(format, maxQuality);

            // If max quality at this scale is under target, we're done!
            if (blob.size <= targetBytes) {
                return this.createCompressResult(blob, currentWidth, currentHeight, format, Math.round(maxQuality * 100), scale, '');
            }

            // Try min quality
            blob = await this.canvasToBlob(format, minQuality);
            if (blob.size <= targetBytes) {
                // Binary search between min and max
                while (iterations < maxIterations && maxQuality - minQuality > 0.02) {
                    const midQuality = (minQuality + maxQuality) / 2;
                    blob = await this.canvasToBlob(format, midQuality);

                    if (blob.size <= targetBytes) {
                        // This quality works, try higher
                        minQuality = midQuality;
                        bestBlob = blob;
                        bestQuality = midQuality;
                    } else {
                        // Too big, try lower
                        maxQuality = midQuality;
                    }
                    iterations++;
                }

                // Return best result at this scale
                if (bestBlob && bestBlob.size <= targetBytes) {
                    return this.createCompressResult(bestBlob, currentWidth, currentHeight, format, Math.round(bestQuality * 100), scale, '');
                }
            }

            // Min quality still too big, need to scale down more
            scale -= 0.1;
            bestBlob = blob; // Keep the smallest we found
            bestQuality = minQuality;
        }

        // Couldn't achieve target - return the smallest we could get
        if (bestBlob) {
            warning = `Target ${targetKb}KB is very aggressive. Achieved ${(bestBlob.size / 1024).toFixed(1)}KB at ${Math.round(scale * 100 + 10)}% scale, quality ${Math.round(bestQuality * 100)}%.`;
            return this.createCompressResult(bestBlob, currentWidth, currentHeight, format, Math.round(bestQuality * 100), scale + 0.1, warning);
        }

        // Fallback: minimum everything
        this.canvas.width = Math.round(img.width * 0.1);
        this.canvas.height = Math.round(img.height * 0.1);
        this.ctx.drawImage(img, 0, 0, this.canvas.width, this.canvas.height);
        const finalBlob = await this.canvasToBlob(format, 0.05);

        warning = `Target ${targetKb}KB cannot be achieved. Minimum possible: ${(finalBlob.size / 1024).toFixed(1)}KB`;
        return this.createCompressResult(finalBlob, this.canvas.width, this.canvas.height, format, 5, 0.1, warning);
    }

    /**
     * Create compression result with proper metadata.
     */
    createCompressResult(blob, width, height, format, quality, scale, warning) {
        const formatName = format.split('/')[1].toUpperCase();
        const method = scale < 1 ? `Scaled to ${Math.round(scale * 100)}%` : null;
        return {
            blob,
            metadata: {
                width,
                height,
                actualKb: blob.size / 1024,
                format: formatName,
                quality,
                method,
                warning
            }
        };
    }

    /**
     * Expand image to meet minimum file size.
     * Upscales and uses max quality.
     * 
     * @param {HTMLImageElement} img - The loaded image
     * @param {Object} config - { expand_target_kb, format }
     * @returns {Promise<{blob: Blob, metadata: Object}>}
     */
    async expand(img, config) {
        const targetKb = config.expand_target_kb || 200;
        const format = this.getFormat(config.format || 'PNG');
        const targetBytes = targetKb * 1024;

        // Try original size first
        this.canvas.width = img.width;
        this.canvas.height = img.height;
        this.ctx.drawImage(img, 0, 0);

        let blob = await this.canvasToBlob(format, 1.0);

        if (blob.size >= targetBytes) {
            return this.createResult(blob, img, format, 100, '', 'Max quality');
        }

        // Upscale until we reach target
        let scale = 1.1;
        const maxScale = 4.0;
        let newWidth = img.width;
        let newHeight = img.height;

        while (blob.size < targetBytes && scale <= maxScale) {
            newWidth = Math.round(img.width * scale);
            newHeight = Math.round(img.height * scale);

            this.canvas.width = newWidth;
            this.canvas.height = newHeight;
            this.ctx.drawImage(img, 0, 0, newWidth, newHeight);

            blob = await this.canvasToBlob(format, 1.0);

            if (blob.size >= targetBytes) {
                const metadata = {
                    width: newWidth,
                    height: newHeight,
                    actualKb: blob.size / 1024,
                    format: config.format || 'PNG',
                    method: `Upscaled to ${newWidth}×${newHeight}`,
                    warning: ''
                };
                return { blob, metadata };
            }

            scale += 0.2;
        }

        // Return largest we could achieve
        const metadata = {
            width: newWidth,
            height: newHeight,
            actualKb: blob.size / 1024,
            format: config.format || 'PNG',
            method: 'Maximum possible',
            warning: `Target ${targetKb}KB is too high. Expanded to maximum.`
        };
        return { blob, metadata };
    }

    /**
     * Resize image to specified dimensions.
     * 
     * @param {HTMLImageElement} img - The loaded image
     * @param {Object} config - { width, height, maintain_aspect, format }
     * @returns {Promise<{blob: Blob, metadata: Object}>}
     */
    async resize(img, config) {
        let width = config.width || img.width;
        let height = config.height || img.height;
        const maintainAspect = config.maintain_aspect !== false;
        const format = this.getFormat(config.format || 'PNG');

        if (maintainAspect) {
            const aspectRatio = img.height / img.width;
            height = Math.round(width * aspectRatio);
        }

        this.canvas.width = width;
        this.canvas.height = height;

        // Use high quality scaling
        this.ctx.imageSmoothingEnabled = true;
        this.ctx.imageSmoothingQuality = 'high';
        this.ctx.drawImage(img, 0, 0, width, height);

        const quality = format === 'image/png' ? undefined : 0.95;
        const blob = await this.canvasToBlob(format, quality);

        const metadata = {
            width,
            height,
            actualKb: blob.size / 1024,
            format: config.format || 'PNG',
            quality: quality ? Math.round(quality * 100) : null,
            method: null,
            warning: ''
        };

        return { blob, metadata };
    }

    /**
     * Resize and compress in one operation.
     * 
     * @param {HTMLImageElement} img - The loaded image
     * @param {Object} config - Combined resize and compress config
     * @returns {Promise<{blob: Blob, metadata: Object}>}
     */
    async resizeAndCompress(img, config) {
        // First resize
        let width = config.width || img.width;
        let height = config.height || img.height;
        const maintainAspect = config.maintain_aspect !== false;

        if (maintainAspect) {
            const aspectRatio = img.height / img.width;
            height = Math.round(width * aspectRatio);
        }

        this.canvas.width = width;
        this.canvas.height = height;
        this.ctx.imageSmoothingEnabled = true;
        this.ctx.imageSmoothingQuality = 'high';
        this.ctx.drawImage(img, 0, 0, width, height);

        // Create a temporary image from resized canvas
        const resizedBlob = await this.canvasToBlob('image/png', 1.0);
        const resizedImg = await this.loadImage(new File([resizedBlob], 'temp.png'));

        // Then compress
        const result = await this.compress(resizedImg, config);

        // Update dimensions in metadata
        result.metadata.width = width;
        result.metadata.height = height;

        URL.revokeObjectURL(resizedImg.src);

        return result;
    }

    /**
     * Convert canvas to Blob.
     * @param {string} format - MIME type
     * @param {number} quality - Quality 0-1
     * @returns {Promise<Blob>}
     */
    canvasToBlob(format, quality) {
        return new Promise((resolve) => {
            this.canvas.toBlob(resolve, format, quality);
        });
    }

    /**
     * Get MIME type from format string.
     * @param {string} format - Format name (JPEG, PNG, WEBP)
     * @returns {string} MIME type
     */
    getFormat(format) {
        const formats = {
            'JPEG': 'image/jpeg',
            'JPG': 'image/jpeg',
            'PNG': 'image/png',
            'WEBP': 'image/webp'
        };
        return formats[format.toUpperCase()] || 'image/jpeg';
    }

    /**
     * Create result object with metadata.
     */
    createResult(blob, img, format, quality, warning = '', method = null) {
        const formatName = format.split('/')[1].toUpperCase();
        return {
            blob,
            metadata: {
                width: this.canvas.width,
                height: this.canvas.height,
                actualKb: blob.size / 1024,
                format: formatName,
                quality,
                method,
                warning
            }
        };
    }
}

// Export singleton
export const imageProcessor = new ImageProcessor();
