import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {transformSync} from 'esbuild';
import {createElement} from 'react';
import {renderToStaticMarkup} from 'react-dom/server';

test('answer markup and scientific notation', async () => {
  const src = readFileSync('src/components/Answer.jsx','utf8').replace("import 'katex/dist/katex.min.css';", '');
  const code = transformSync(src,{loader:'jsx',jsx:'automatic',format:'cjs'}).code;
  const {createRequire} = await import('node:module');
  const mod = {};
  new Function('module','require',code)(mod,createRequire(import.meta.url));
  const html = renderToStaticMarkup(createElement(mod.exports.default, null,
    '**Result**&#x20;± µ Å $x^2$\n\n|A|B|\n|-|-|\n|1|2|\n\n<script>alert(1)</script>'));
  for (const token of ['<strong>Result</strong>', '<table>', 'katex', '± µ Å']) assert.ok(html.includes(token));
  assert.doesNotMatch(html, /<script|&#x20;/);
  const embedded = renderToStaticMarkup(createElement(mod.exports.default, {embedded:true},
    '&#x43;&#x44;&#x20; $\\mug$ $\\unknowncommand$'));
  assert.match(embedded, /CD/);
  assert.match(embedded, /µg/);
  assert.doesNotMatch(embedded, /katex-error|ParseError|Copy answer|&#x/);
  assert.match(html, /overflow-x-auto/);
});
