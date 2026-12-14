// pembayaran/components/RiwayatDetail0366.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatDetail0366(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.empty.hint', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.hint'));
  lines.push(t ('pembayaran.header.cta'));
  lines.push(t('pembayaran.detail.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.banner.action', { amount: fmtRp(total) }));
  return lines;
}

