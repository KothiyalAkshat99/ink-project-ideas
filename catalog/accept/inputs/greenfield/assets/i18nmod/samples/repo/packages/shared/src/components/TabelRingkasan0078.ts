// shared/components/TabelRingkasan0078.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelRingkasan0078(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.footer.action'));
  lines.push(t('shared.error.action'));
  lines.push(t('shared.detail.caption'));
  lines.push(tp("shared.count.items", items.length));
  return lines;
}

