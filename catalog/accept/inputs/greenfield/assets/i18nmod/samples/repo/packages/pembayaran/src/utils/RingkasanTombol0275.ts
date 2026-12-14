// pembayaran/utils/RingkasanTombol0275.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTombol0275(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.detail.hint'));
  lines.push(t('pembayaran.footer.subtitle'));
  lines.push(t('pembayaran.header.subtitle'));
  lines.push(t('pembayaran.summary.action'));
  lines.push(t('pembayaran.detail.cta'));
  return lines;
}

