import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { renderToStaticMarkup } from 'react-dom/server';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { Button, cn } from '@/index';

function CheckIcon() {
  return <svg data-testid="icon" />;
}

describe('Button', () => {
  afterEach(cleanup);

  it('renders cleanly on the server with a safe default type and its icon', () => {
    const html = renderToStaticMarkup(
      <Button variant="secondary" icon={CheckIcon}>
        Save
      </Button>,
    );
    expect(html).toContain('type="button"');
    expect(html).toContain('<svg');
    expect(html).toContain('cursor-pointer');
  });

  it('renders a ghost button without an icon', () => {
    render(<Button variant="ghost">Cancel</Button>);
    expect(screen.getByRole('button', { name: 'Cancel' }).querySelector('svg')).toBeNull();
  });

  it('invokes onClick when active and suppresses clicks when disabled', async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();
    const { rerender } = render(
      <Button icon={CheckIcon} onClick={onClick}>
        Submit
      </Button>,
    );

    await user.click(screen.getByRole('button', { name: 'Submit' }));
    expect(onClick).toHaveBeenCalledTimes(1);

    rerender(
      <Button
        icon={CheckIcon}
        disabled
        disabledReason="Fill in every field first"
        onClick={onClick}
      >
        Submit
      </Button>,
    );
    const disabledBtn = screen.getByRole('button', { name: 'Submit' });
    expect(disabledBtn).toHaveAttribute('aria-disabled', 'true');
    await user.click(disabledBtn);
    expect(onClick).toHaveBeenCalledTimes(1);
  });

  it('says why it is disabled in a tooltip that Escape closes', async () => {
    const user = userEvent.setup();
    render(
      <Button icon={CheckIcon} disabled disabledReason="Fill in every field first">
        Submit
      </Button>,
    );
    const button = screen.getByRole('button', { name: 'Submit' });
    expect(button).toHaveAccessibleDescription('Fill in every field first');
    await user.tab();
    expect(screen.getByRole('tooltip')).toBeVisible();
    await user.keyboard('{Escape}');
    expect(screen.queryByRole('tooltip')).toBeNull();
    await user.hover(button);
    expect(screen.getByRole('tooltip')).toBeVisible();
    await user.unhover(button);
    await user.tab();
    expect(screen.queryByRole('tooltip')).toBeNull();
  });

  it('merges truthy class names only', () => {
    expect(cn('base', false, undefined, null, 'active')).toBe('base active');
  });
});
