import { describe, expect, it } from 'vitest';
import { cn } from '@/lib/cn';

describe('cn', () => {
  it('lets the consumer class win over the library class', () => {
    expect(cn('px-3 bg-primary', 'px-4')).toBe('bg-primary px-4');
    expect(cn('bg-primary', 'bg-surface')).toBe('bg-surface');
  });

  it('drops falsy values', () => {
    expect(cn('p-2', false, null, undefined, 'text-ink')).toBe('p-2 text-ink');
  });
});
