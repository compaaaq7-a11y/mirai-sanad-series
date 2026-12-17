// Small helpers shared by the renderer's modules.

// Throw instead of exiting immediately so `finally` blocks can close Chrome,
// the DevTools socket, the local server, and any temporary render files.
export const die = (msg) => { throw new Error(msg); };
export const withTimeout = (p, ms, msg) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error(msg)), ms).unref())]);
