// pembayaran/components/MenuKosong0489.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuKosong0489(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shipping.courier.' + status));
  lines.push(t('pembayaran.summary.action'));
  lines.push(t('pembayaran.banner.note'));
  lines.push(t('pembayaran.banner.title'));
  return lines;
}

