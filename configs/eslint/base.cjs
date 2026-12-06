// A deliberately framework-independent ESLint flat configuration.
// Consumers add their framework and TypeScript language configurations.
module.exports = [
  {
    linterOptions: {
      reportUnusedDisableDirectives: 'error',
    },
  },
  {
    // Path standard (docs/engineering-standard/path-standard.md): code imports
    // through the @/ alias, never a relative specifier.
    rules: {
      'no-restricted-imports': [
        'error',
        {
          patterns: [
            {
              regex: '^\\.{1,2}/',
              message: 'Import through the @/ alias (path standard), never a relative path.',
            },
          ],
        },
      ],
    },
  },
];
