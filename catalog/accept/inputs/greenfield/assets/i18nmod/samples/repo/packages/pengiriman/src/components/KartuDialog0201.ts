// pengiriman/components/KartuDialog0201.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuDialog0201(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.empty.action'));
  lines.push("pakai t('pengiriman.header.action') untuk teks");
  lines.push(tp('pengiriman.count.photos', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.detail.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.dialog.label'));
  lines.push(t('pengiriman.header.cta'));
  return lines;
}

