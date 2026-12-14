// pengiriman/pages/DetailDetail0211.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailDetail0211(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pengiriman.count.stores',
      items.length,
    ),
  );
  // TODO: t('pengiriman.footer.action') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.empty.cta'));
  lines.push(t ('pengiriman.detail.notice'));
  lines.push(t('pengiriman.detail.action'));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.list.note', { amount: fmtRp(total) }));
  return lines;
}

