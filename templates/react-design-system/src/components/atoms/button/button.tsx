import { type ComponentProps, type ComponentType, type SVGProps, useId, useState } from 'react';
import { cn } from '@/lib/cn';

export type ButtonVariant = 'primary' | 'secondary' | 'ghost';

/** Any SVG icon component; the library maps its own icon set to it. */
export type ButtonIcon = ComponentType<SVGProps<SVGSVGElement>>;

/** A filled or outlined button leads with an icon; a ghost button carries none. */
export type ButtonIconProps =
  { variant?: 'primary' | 'secondary'; icon: ButtonIcon } | { variant: 'ghost'; icon?: never };

/** A disabled button stays focusable and says why, in a tooltip on hover and focus. */
export type ButtonDisabledProps =
  { disabled?: false; disabledReason?: never } | { disabled: true; disabledReason: string };

export type ButtonProps = Omit<ComponentProps<'button'>, 'disabled'> &
  ButtonIconProps &
  ButtonDisabledProps;

const variantClasses: Record<ButtonVariant, string> = {
  primary: 'bg-primary text-on-primary not-aria-disabled:hover:bg-primary-hover',
  secondary: 'border border-border bg-surface text-ink not-aria-disabled:hover:opacity-90',
  ghost: 'bg-transparent text-ink not-aria-disabled:hover:bg-surface',
};

export function Button({
  children,
  className,
  disabled = false,
  disabledReason,
  icon: Icon,
  onClick,
  type = 'button',
  variant = 'primary',
  ...props
}: ButtonProps) {
  const reasonId = useId();
  const [open, setOpen] = useState(false);
  const button = (
    <button
      type={type}
      aria-disabled={disabled || undefined}
      aria-describedby={disabled ? reasonId : undefined}
      className={cn(
        'inline-flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-lg px-4 text-sm font-medium',
        'transition-[color,background-color,opacity,scale] duration-150 not-aria-disabled:active:scale-[0.97] motion-reduce:scale-none',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2',
        variantClasses[variant],
        disabled && 'cursor-not-allowed opacity-60',
        className,
      )}
      onClick={(event) => {
        if (disabled) {
          event.preventDefault();
          return;
        }
        onClick?.(event);
      }}
      {...props}
    >
      {Icon && <Icon aria-hidden="true" focusable="false" className="size-4 shrink-0" />}
      {children}
    </button>
  );
  if (!disabled) return button;
  // A minimal tooltip: a library replaces it with its own Tooltip atom (section 5, rule 8).
  return (
    // eslint-disable-next-line jsx-a11y/no-static-element-interactions -- listens to events that bubble from the button
    <span
      className="relative inline-flex"
      onBlur={() => setOpen(false)}
      onFocus={() => setOpen(true)}
      onKeyDown={(event) => {
        if (event.key === 'Escape') setOpen(false);
      }}
      onPointerEnter={() => setOpen(true)}
      onPointerLeave={() => setOpen(false)}
    >
      {button}
      <span
        role="tooltip"
        id={reasonId}
        hidden={!open}
        className="absolute bottom-full left-1/2 z-50 w-max max-w-60 -translate-x-1/2 pb-1"
      >
        <span className="block rounded-md bg-ink px-2 py-1 text-xs text-surface">
          {disabledReason}
        </span>
      </span>
    </span>
  );
}
