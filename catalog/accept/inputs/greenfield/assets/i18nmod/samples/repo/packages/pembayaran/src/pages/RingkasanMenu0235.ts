// pembayaran/pages/RingkasanMenu0235.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanMenu0235(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.note'));
  lines.push(t ('pembayaran.form.caption'));
  lines.push(t('pembayaran.footer.hint'));
  lines.push(t('pembayaran.error.label'));
  return lines;
}

