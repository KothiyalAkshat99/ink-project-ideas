// cart/components/StatusTombol0456.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusTombol0456(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.hint', { amount: fmtRp(total) }));
  lines.push(t('cart.header.subtitle', { amount: fmtRp(total) }));
  lines.push("pakai t('cart.empty.title') untuk teks");
  lines.push(tracker.t('klik'));
  return lines;
}

