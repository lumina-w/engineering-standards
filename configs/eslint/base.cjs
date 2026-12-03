// A deliberately framework-independent ESLint flat configuration.
// Consumers add their framework and TypeScript language configurations.
module.exports = [
  {
    linterOptions: {
      reportUnusedDisableDirectives: 'error',
    },
  },
];
