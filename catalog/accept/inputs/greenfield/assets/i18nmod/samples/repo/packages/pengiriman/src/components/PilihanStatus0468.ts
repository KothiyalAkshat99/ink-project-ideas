// pengiriman/components/PilihanStatus0468.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanStatus0468(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tp('pengiriman.count.vouchers', items.length));
  lines.push(t('pengiriman.summary.help'));
  lines.push(t('pengiriman.empty.label'));
  // TODO: t('pengiriman.error.hint') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.footer.help'));
  lines.push(t('pengiriman.form.hint', { amount: fmtRp(total) }));
  return lines;
}

