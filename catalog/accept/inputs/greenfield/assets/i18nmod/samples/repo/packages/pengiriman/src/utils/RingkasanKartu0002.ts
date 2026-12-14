// pengiriman/utils/RingkasanKartu0002.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKartu0002(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pengiriman.form.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.form.title', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.hint', { amount: fmtRp(total) }));
  // TODO: t('pengiriman.banner.hint') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.summary.help', { amount: fmtRp(total) }));
  lines.push(tp('pengiriman.count.items', items.length));
  lines.push(tracker.t('klik'));
  return lines;
}

