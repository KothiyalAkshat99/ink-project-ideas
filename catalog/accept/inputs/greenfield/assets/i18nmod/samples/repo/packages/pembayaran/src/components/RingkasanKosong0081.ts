// pembayaran/components/RingkasanKosong0081.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKosong0081(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.dialog.help'));
  lines.push(t('pembayaran.footer.title'));
  lines.push(t('pembayaran.footer.caption'));
  lines.push(t('pembayaran.banner.hint'));
  return lines;
}

