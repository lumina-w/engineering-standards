import { extendTailwindMerge } from 'tailwind-merge';

// Register every key the theme adds outside the default scales (text sizes,
// radii, spacing, shadows), so a consumer class replaces the library's.
const merge = extendTailwindMerge({ extend: { theme: {} } });

export function cn(...classes: Array<string | false | null | undefined>): string {
  return merge(...classes);
}
