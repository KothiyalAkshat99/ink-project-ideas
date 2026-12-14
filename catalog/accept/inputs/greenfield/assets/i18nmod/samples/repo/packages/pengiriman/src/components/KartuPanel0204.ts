// pengiriman/components/KartuPanel0204.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuPanel0204(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.summary.note'));
  lines.push(t('pengiriman.detail.note', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.summary.label'));
  lines.push(tp('pengiriman.count.vouchers', items.length));
  lines.push("pakai t('pengiriman.header.cta') untuk teks");
  lines.push(t('pengiriman.list.note'));
  lines.push("pakai t('pengiriman.detail.subtitle') untuk teks");
  return lines;
}

