import type { Preview } from '@storybook/react-vite';
import { themes } from 'storybook/theming';
import '@/styles/index.css';

// The documentation always renders in the light theme; dark values are documented as data.
document.documentElement.setAttribute('data-theme', 'light');

const preview: Preview = {
  parameters: {
    layout: 'padded',
    a11y: { test: 'error' },
    docs: { theme: themes.light },
    options: {
      storySort: {
        method: 'alphabetical',
        order: ['Guides', 'Foundations', 'Atoms', 'Molecules', 'Organisms', 'Templates'],
      },
    },
  },
  decorators: [
    (Story) => (
      <div className="bg-bg p-4 text-ink">
        <Story />
      </div>
    ),
  ],
};

export default preview;
