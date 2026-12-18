import type { Meta, StoryObj } from '@storybook/react-vite';
import { Button } from '@/components/atoms/button';

// Only Docs and Playground appear in the sidebar; the other stories are
// tested and shown by the Docs page (Design System Documentation Standard, section 6).
const meta = {
  title: 'Atoms/Button',
  component: Button,
  tags: ['beta'],
  args: {
    children: 'Save changes',
  },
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

export const Disabled: Story = {
  tags: ['!dev'],
  args: {
    disabled: true,
  },
};
