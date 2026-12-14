// cart/components/RiwayatRiwayat0009.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatRiwayat0009(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.summary.help'));
  lines.push(t('cart.error.subtitle'));
  lines.push(t('cart.summary.note', { amount: fmtRp(total) }));
  lines.push(t('cart.header.label', { amount: fmtRp(total) }));
  return lines;
}

