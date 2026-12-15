// pembayaran/pages/RingkasanFilter0100.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanFilter0100(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.banner.notice'));
  lines.push(t('pembayaran.empty.notice'));
  lines.push(t(`order.status.${status}`));
  lines.push(t('pembayaran.list.action', { amount: fmtRp(total) }));
  return lines;
}

