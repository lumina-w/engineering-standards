import { describe, expect, it } from 'vitest';
import { renderToStaticMarkup } from 'react-dom/server';
import { Button } from '../src/components/atoms/button';

describe('Button', () => {
  it('renders on the server with a safe default type', () => {
    expect(renderToStaticMarkup(<Button>Save</Button>)).toContain('type="button"');
  });
  it('forwards button attributes', () => {
    expect(renderToStaticMarkup(<Button disabled>Save</Button>)).toContain('disabled');
  });
});
