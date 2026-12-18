import type { Meta, StoryObj } from '@storybook/react-vite';
import type { SVGProps } from 'react';
import { Button } from '@/components/atoms/button';

// A placeholder glyph: a library passes the icons of its own icon set.
function CheckIcon(props: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={2} {...props}>
      <path d="M5 12l5 5L20 7" />
    </svg>
  );
}

// Only Docs and Playground appear in the sidebar; the other stories are
// tested and shown by the Docs page (Design System Documentation Standard, section 6).
const meta = {
  title: 'Atoms/Button',
  component: Button,
  tags: ['beta'],
  args: {
    children: 'Save changes',
    icon: CheckIcon,
  },
  argTypes: { icon: { control: false } },
} satisfies Meta<typeof Button>;

export default meta;
type Story = StoryObj<typeof meta>;

export const Playground: Story = {};

export const Primary: Story = {
  tags: ['!dev'],
  args: {
    variant: 'primary',
  },
};

export const Secondary: Story = {
  tags: ['!dev'],
  args: {
    variant: 'secondary',
  },
};

export const Hover: Story = {
  tags: ['!dev'],
  parameters: { pseudo: { hover: ['button'] } },
};

export const Disabled: Story = {
  tags: ['!dev'],
  args: {
    disabled: true,
    disabledReason: 'Fill in every field first',
  },
};
