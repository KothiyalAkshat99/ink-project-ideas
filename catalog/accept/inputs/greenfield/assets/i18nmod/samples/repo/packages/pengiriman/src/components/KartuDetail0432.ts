// pengiriman/components/KartuDetail0432.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDetail0432(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pengiriman.header.title'));
  // TODO: t('pengiriman.dialog.caption') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.error.caption', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.banner.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.title', { amount: fmtRp(total) }));
  return lines;
}

