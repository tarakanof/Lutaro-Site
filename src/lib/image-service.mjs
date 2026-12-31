/**
 * Astro's own image service, with more effort for the AVIF files phones get: the same quality in fewer bytes.
 * It takes about three times as long, so larger files are left alone. Astro has no setting for that: here its
 * service does the resizing and hands the result over without loss.
 */
import sharp from 'sharp';
import astro from 'astro/assets/services/sharp';

const SMALL = 1400;

export default {
  ...astro,
  async transform(input, options, config) {
    if (options.format !== 'avif' || !(options.width <= SMALL)) return astro.transform(input, options, config);
    const { data } = await astro.transform(input, { ...options, format: 'png', quality: undefined }, config);
    const quality = Number.parseInt(options.quality, 10);
    return { data: await sharp(data).avif({ effort: 6, ...(quality && { quality }) }).toBuffer(), format: 'avif' };
  },
};
