// pembayaran/components/KosongInfo0363.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongInfo0363(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('pembayaran.summary.subtitle') untuk teks");
  lines.push(t('pembayaran.dialog.hint'));
  lines.push(t('pembayaran.list.action', { amount: fmtRp(total) }));
  return lines;
}

