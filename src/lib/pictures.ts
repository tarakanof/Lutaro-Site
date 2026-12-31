import { getImage } from 'astro:assets';
import type { ImageMetadata } from 'astro';

export interface Source { src: ImageMetadata; widths: number[]; sizes: string }
export const PHONE = '(max-width: 700px)';

/** srcset for one picture in one format; widths larger than the master are dropped. */
export async function srcset({ src, widths }: Source, format: 'avif' | 'webp', quality: number) {
  const list = widths.filter((w) => w <= src.width);
  if (list.length === 0) list.push(src.width);
  const made = await Promise.all(list.map((width) => getImage({ src, width, format, quality })));
  return { set: made.map((image, i) => `${image.src} ${list[i]}w`).join(', '), last: made[made.length - 1].src };
}
