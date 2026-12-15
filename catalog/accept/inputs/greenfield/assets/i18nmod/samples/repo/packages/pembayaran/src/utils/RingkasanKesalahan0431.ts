// pembayaran/utils/RingkasanKesalahan0431.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKesalahan0431(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.banner.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.detail.subtitle'));
  lines.push(t('pembayaran.header.caption'));
  lines.push(t('pembayaran.summary.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.banner.caption'));
  lines.push(t('pembayaran.header.caption'));
  return lines;
}

