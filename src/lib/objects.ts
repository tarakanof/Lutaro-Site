/** The object of every help topic, by the topic's id in help.mjs. */
import type { ImageMetadata } from 'astro';
import camera from '../assets/help/topic-camera.webp';
import connect from '../assets/help/topic-connect.webp';
import fix from '../assets/help/topic-fix.webp';
import library from '../assets/help/topic-library.webp';
import more from '../assets/help/topic-more.webp';
import pro from '../assets/help/topic-pro.webp';
import start from '../assets/help/topic-start.webp';

export const OBJECTS: Record<string, ImageMetadata> = { start, connect, fix, camera, library, pro, more };
