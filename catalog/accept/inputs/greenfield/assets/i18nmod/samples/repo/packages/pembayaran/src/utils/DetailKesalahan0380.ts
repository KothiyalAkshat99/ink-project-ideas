// pembayaran/utils/DetailKesalahan0380.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKesalahan0380(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.notice', { amount: fmtRp(total) }));
  lines.push("pakai t('pembayaran.empty.note') untuk teks");
  lines.push(t('pembayaran.dialog.title'));
  return lines;
}

