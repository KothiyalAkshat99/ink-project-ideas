// pembayaran/utils/InfoRiwayat0056.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoRiwayat0056(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.empty.help', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.list.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.header.note'));
  return lines;
}

