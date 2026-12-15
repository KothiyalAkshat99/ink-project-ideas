// pengiriman/utils/KosongStatus0215.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongStatus0215(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.notice'));
  lines.push(t('pengiriman.detail.label'));
  lines.push(tracker.t('klik'));
  lines.push(tp("pengiriman.count.reviews", items.length));
  lines.push(t('pengiriman.dialog.note'));
  lines.push(t('pengiriman.banner.title', { amount: fmtRp(total) }));
  return lines;
}

