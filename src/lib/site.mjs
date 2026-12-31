/** Facts more than one page needs. URLs come from astro.config.mjs. */
export const APP_ID = '6799778506';
export const APP_STORE_URL = `https://apps.apple.com/app/lutaro/id${APP_ID}`;
export const SUPPORT_EMAIL = 'lutaro@akitaka.me';

/** '' at the root of a domain, or '/folder': put it in front of a path that starts with '/'. */
export const base = (import.meta.env?.BASE_URL ?? '/').replace(/\/$/, '');
