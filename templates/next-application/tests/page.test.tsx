import { renderToStaticMarkup } from 'react-dom/server';
import { expect, test } from 'vitest';
import Home from '../src/app/page';

test('renders the application heading in a main landmark', () => {
  expect(renderToStaticMarkup(<Home />)).toMatch(/<main[^>]*>.*<h1[^>]*>Application<\/h1>.*<\/main>/);
});
