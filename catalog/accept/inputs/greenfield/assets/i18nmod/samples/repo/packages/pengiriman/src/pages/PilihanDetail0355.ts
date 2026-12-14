// pengiriman/pages/PilihanDetail0355.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0355(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.footer.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t ('pengiriman.footer.notice'));
  lines.push(tp('pengiriman.count.items', items.length));
  // TODO: t('pengiriman.error.caption') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.banner.help', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.error.caption'));
  return lines;
}

