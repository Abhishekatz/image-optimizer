/**
 * FormReady - Processor Factory
 * https://formready.in
 * 
 * Abstraction layer that allows easy switching between
 * client-side and server-side processing.
 * 
 * Usage:
 *   import { getProcessor } from './processorFactory.js';
 *   const processor = getProcessor();
 *   const result = await processor.process(file, mode, config);
 * 
 * To switch to server-side processing in the future:
 *   1. Create ServerProcessor class with same interface
 *   2. Change USE_SERVER to true or add environment check
 */

import { ImageProcessor } from './imageProcessor.js';
// Future: import { ServerProcessor } from './serverProcessor.js';

// Configuration - set to true when you want to use server-side processing
const USE_SERVER = false;

// Future: API endpoint for server processing
const API_ENDPOINT = '/api/images/process';

/**
 * Get the appropriate processor based on configuration.
 * @returns {ImageProcessor} The image processor instance
 */
export function getProcessor() {
    if (USE_SERVER) {
        // Future: return new ServerProcessor(API_ENDPOINT);
        console.warn('Server processing not implemented yet, using client-side');
    }
    return new ImageProcessor();
}

/**
 * Check if we're using server-side processing.
 * @returns {boolean}
 */
export function isServerProcessing() {
    return USE_SERVER;
}

/**
 * Template for future ServerProcessor class.
 * Uncomment and implement when backend is needed.
 * 
 * class ServerProcessor {
 *     constructor(apiEndpoint) {
 *         this.apiEndpoint = apiEndpoint;
 *     }
 * 
 *     async process(file, mode, config) {
 *         const formData = new FormData();
 *         formData.append('image', file);
 *         formData.append('mode', mode);
 *         formData.append('config', JSON.stringify(config));
 * 
 *         const response = await fetch(this.apiEndpoint, {
 *             method: 'POST',
 *             body: formData
 *         });
 * 
 *         if (!response.ok) {
 *             throw new Error('Processing failed');
 *         }
 * 
 *         const blob = await response.blob();
 *         const metadata = {
 *             actualKb: parseFloat(response.headers.get('X-Actual-Size-KB')),
 *             width: parseInt(response.headers.get('X-Width')),
 *             height: parseInt(response.headers.get('X-Height')),
 *             format: response.headers.get('X-Format'),
 *             quality: parseInt(response.headers.get('X-Quality')),
 *             method: response.headers.get('X-Method'),
 *             warning: response.headers.get('X-Warning')
 *         };
 * 
 *         return { blob, metadata };
 *     }
 * 
 *     async compress(file, config) {
 *         return this.process(file, 'compress', config);
 *     }
 * 
 *     async resize(file, config) {
 *         return this.process(file, 'resize', config);
 *     }
 * 
 *     async expand(file, config) {
 *         return this.process(file, 'expand', config);
 *     }
 * }
 */
