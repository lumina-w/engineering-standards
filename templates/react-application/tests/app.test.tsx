import { renderToStaticMarkup } from 'react-dom/server';
import { expect, test } from 'vitest';
import { App } from '../src/app';

test('renders the application heading inside a main landmark', () => {
  const markup = renderToStaticMarkup(<App />);
  expect(markup).toMatch(/<main[^>]*>.*<h1[^>]*>Application<\/h1>.*<\/main>/);
});
