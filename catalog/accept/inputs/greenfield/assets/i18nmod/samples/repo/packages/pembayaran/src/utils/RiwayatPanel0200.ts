// pembayaran/utils/RiwayatPanel0200.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatPanel0200(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.list.subtitle'));
  lines.push(t('pembayaran.list.subtitle', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.label'));
  lines.push(t('pembayaran.form.subtitle'));
  lines.push(t('pembayaran.header.cta'));
  lines.push(t('pembayaran.header.notice'));
  return lines;
}

