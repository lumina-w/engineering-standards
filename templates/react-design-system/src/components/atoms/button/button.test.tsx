import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderToStaticMarkup } from 'react-dom/server';
import { describe, expect, it, vi } from 'vitest';
import { Button, cn } from '@/index';

describe('Button', () => {
  it('renders cleanly on the server with a safe default type', () => {
    const html = renderToStaticMarkup(<Button variant="secondary">Save</Button>);
    expect(html).toContain('type="button"');
    expect(html).toContain('Save');
  });

  it('invokes onClick when active and suppresses clicks when disabled', async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();
    const { rerender } = render(<Button onClick={onClick}>Submit</Button>);

    await user.click(screen.getByRole('button', { name: 'Submit' }));
    expect(onClick).toHaveBeenCalledTimes(1);

    rerender(
      <Button disabled onClick={onClick}>
        Submit
      </Button>,
    );
    const disabledBtn = screen.getByRole('button', { name: 'Submit' });
    expect(disabledBtn).toHaveAttribute('aria-disabled', 'true');
    await user.click(disabledBtn);
    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it('merges truthy class names only', () => {
    expect(cn('base', false, undefined, null, 'active')).toBe('base active');
  });
});
