import { useRef, useState } from 'react';
import Markdown from 'react-markdown';
import gfm from 'remark-gfm';
import math from 'remark-math';
import katex from 'rehype-katex';
import 'katex/dist/katex.min.css';

export default function Answer({ children, embedded = false }) {
  const body = useRef(null);
  const [label, setLabel] = useState('Copy answer');
  async function copy() {
    const node = body.current.cloneNode(true);
    node.querySelectorAll('.katex').forEach(el => el.replaceWith(el.querySelector('.katex-html')?.textContent || el.textContent));
    node.querySelectorAll('li').forEach(el => el.prepend('• '));
    node.querySelectorAll('tr').forEach(row => row.replaceWith(Array.from(row.cells, cell => cell.textContent).join(' | ') + '\n'));
    node.querySelectorAll('p,h1,h2,h3,h4,li,br').forEach(el => el.after('\n'));
    try {
      await navigator.clipboard.writeText(node.textContent.replace(/\n{3,}/g, '\n\n').trim());
      setLabel('Copied');
    } catch {
      setLabel('Copy unavailable');
    }
  }
  const source = children.replace(/\\\*\\\*([^\n*]+)\\\*\\\*/g, '**$1**');
  const clean = source.replace(/\$\\mug\$/g, 'µg').replace(/\\mug\b/g, 'µg')
    .replace(/^([ \t]*[-*] )[-*] /gm, '$1').replace(/\n{3,}/g, '\n\n');
  return <><div ref={body} className="answer min-w-0 whitespace-normal leading-relaxed [overflow-wrap:anywhere]">
    <Markdown skipHtml remarkPlugins={[gfm, math]} rehypePlugins={[[katex, {trust:false, maxExpand:200, maxSize:10}]]}
      components={{
        span: ({node, children, ...props}) => props.className === 'katex-error'
          ? <span>{children}</span> : <span {...props}>{children}</span>,
        img: () => null,
        a: ({children}) => <span>{children}</span>,
        table: ({children}) => <div className="overflow-x-auto"><table>{children}</table></div>
      }}>{clean}</Markdown>
  </div>{!embedded && <button type="button" className="mt-2 text-xs text-slate-500" onClick={copy}>{label}</button>}</>;
}
