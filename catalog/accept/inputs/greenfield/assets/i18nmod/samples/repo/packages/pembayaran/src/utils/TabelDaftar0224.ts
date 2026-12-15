// pembayaran/utils/TabelDaftar0224.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelDaftar0224(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.stores',
      items.length,
    ),
  );
  lines.push(
    tp(
      'pembayaran.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pembayaran.dialog.notice'));
  lines.push(t('pembayaran.header.action'));
  return lines;
}

