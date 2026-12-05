import { type ReactNode, createElement, useMemo } from 'react'
import { RICH_PROSE } from '@/lib/field'
import { plainText } from '@/lib/richText'

const TAGS: Record<string, string> = { P: 'p', BR: 'br', STRONG: 'strong', B: 'strong', EM: 'em', I: 'em', U: 'u', UL: 'ul', OL: 'ol', LI: 'li' }
const SKIP = new Set(['SCRIPT', 'STYLE', 'TEMPLATE'])

function toReact(node: Node, key: number): ReactNode {
  if (node.nodeType === Node.TEXT_NODE) return node.textContent
  if (node.nodeType !== Node.ELEMENT_NODE) return null
  const el = node as Element
  if (SKIP.has(el.tagName)) return null
  const tag = TAGS[el.tagName]
  if (tag === 'br') return <br key={key} />
  const kids = [...el.childNodes].map(toReact)
  return tag ? createElement(tag, { key }, kids) : <span key={key}>{kids}</span>
}

/** A formatted Mô tả / Ghi chú when read (CR-015 mục 4). Built element by element from the allowed tags only (never
 *  innerHTML), so nothing in the text can run. Text without tags (from the xlsx) is one paragraph. `lines` = a short
 *  cell or card: the letters only, cut after that many lines. Nothing written = "—", like every empty value (decision
 *  0018 B6: no cue text such as "Chưa có mô tả"). */
export default function RichText({ value, lines, className = '' }: { value: string | null | undefined; lines?: 2 | 3; className?: string }) {
  const text = useMemo(() => plainText(value), [value])
  // parsed once per text, not on every render of the page around it (CR-028 mục 6: a key typed in a drawer re-rendered it)
  const nodes = useMemo(() => (value && value.includes('<') ? [...new DOMParser().parseFromString(value, 'text/html').body.childNodes].map(toReact) : null), [value])
  if (!text) return <span className="text-muted-foreground">—</span>
  if (lines) return <p className={`${lines === 2 ? 'line-clamp-2' : 'line-clamp-3'} ${className}`} title={text}>{text}</p>
  if (!nodes) return <p className={`whitespace-pre-line ${className}`}>{value}</p>
  return <div className={`${RICH_PROSE} ${className}`}>{nodes}</div>
}
