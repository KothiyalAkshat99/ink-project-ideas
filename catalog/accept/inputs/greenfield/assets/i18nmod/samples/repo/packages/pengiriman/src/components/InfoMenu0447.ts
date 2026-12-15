// pengiriman/components/InfoMenu0447.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoMenu0447(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pengiriman.form.subtitle'));
  lines.push("pakai t('pengiriman.summary.cta') untuk teks");
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.error.note', { amount: fmtRp(total) }));
  lines.push(tp('pengiriman.count.vouchers', items.length));
  lines.push(t('pengiriman.detail.subtitle'));
  return lines;
}

