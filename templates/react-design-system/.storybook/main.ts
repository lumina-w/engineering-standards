import { join } from 'node:path';
import type { StorybookConfig } from '@storybook/react-vite';

const config: StorybookConfig = {
  // Storybook runs from the package root; the path standard allows no '..'.
  stories: [join(process.cwd(), 'src/**/*.stories.@(ts|tsx)')],
  addons: ['@storybook/addon-docs', '@storybook/addon-a11y'],
  framework: { name: '@storybook/react-vite', options: {} },
  // react-docgen-typescript resolves the type unions of the props (a reason required only when
  // the control is disabled), which react-docgen reports as unknown or drops.
  typescript: {
    reactDocgen: 'react-docgen-typescript',
    reactDocgenTypescriptOptions: {
      propFilter: (prop) =>
        prop.name === 'children' || !prop.parent || !prop.parent.fileName.includes('node_modules'),
      shouldExtractLiteralValuesFromEnum: true,
      shouldRemoveUndefinedFromOptional: true,
    },
  },
  core: { disableTelemetry: true },
};

export default config;
