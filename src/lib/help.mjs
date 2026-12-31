/** The help section's shape. The pages themselves are in src/content/help/. */

export const CATEGORIES = [
  { id: 'start', title: 'Start here', text: 'What Lutaro does, which cameras work, and your first look on the camera.' },
  { id: 'connect', title: 'Connect your camera', text: 'Wi-Fi, Bluetooth, hotspot or cable. Pick one and follow the steps.' },
  { id: 'fix', title: 'Fix a problem', text: 'Camera not found, password refused, setting greyed out. Start with what you see.' },
  { id: 'camera', title: 'Use looks on the camera', text: 'Save what is on the camera, and write looks into its slots.' },
  { id: 'library', title: 'Your library', text: 'Make, edit, sort, share and back up your looks.' },
  { id: 'pro', title: 'Lutaro Pro', text: 'Location in your photos, and white balance that follows your profile.' },
  { id: 'more', title: 'Privacy, permissions and support', text: 'What Lutaro asks for and why, and how to reach a person.' },
];
export const CATEGORY_IDS = CATEGORIES.map((category) => category.id);

export const PLATFORMS = { iphone: 'iPhone', ipad: 'iPad', mac: 'Mac' };
export const PLATFORM_IDS = Object.keys(PLATFORMS);

/** Pages in reading order: by category, then by `order`. */
export const inOrder = (entries) =>
  [...entries].sort(
    (a, b) =>
      CATEGORY_IDS.indexOf(a.data.category) - CATEGORY_IDS.indexOf(b.data.category) ||
      a.data.order - b.data.order ||
      a.id.localeCompare(b.id),
  );

/** Fails the build when a page points at one that does not exist. */
export function checkRelated(entries) {
  const known = new Set(entries.map((entry) => entry.id));
  for (const entry of entries) {
    for (const slug of entry.data.related) {
      if (!known.has(slug)) throw new Error(`help/${entry.id}: related page "${slug}" does not exist`);
      if (slug === entry.id) throw new Error(`help/${entry.id}: is related to itself`);
    }
  }
  return entries;
}
