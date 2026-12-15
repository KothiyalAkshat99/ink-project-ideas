// pengiriman/pages/PanelPanel0427.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelPanel0427(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.label'));
  lines.push(t('pengiriman.list.action'));
  lines.push(
    tp(
      'pengiriman.count.photos',
      items.length,
    ),
  );
  lines.push(t('pengiriman.summary.cta'));
  lines.push(
    tp(
      'pengiriman.count.reviews',
      items.length,
    ),
  );
  // TODO: t('pengiriman.summary.action') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.form.note', { amount: fmtRp(total) }));
  return lines;
}

