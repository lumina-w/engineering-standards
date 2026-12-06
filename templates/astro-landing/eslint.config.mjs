import astro from 'eslint-plugin-astro';

export default [
  ...astro.configs.recommended,
  {
    // Path standard: import through the @/ alias, never a relative specifier.
    rules: {
      'no-restricted-imports': [
        'error',
        { patterns: [{ regex: '^\\.{1,2}/', message: 'Import through the @/ alias (path standard).' }] },
      ],
    },
  },
];
