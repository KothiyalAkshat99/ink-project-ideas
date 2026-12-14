// pembayaran/pages/KosongInfo0196.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongInfo0196(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.error.action') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.footer.caption'));
  lines.push(t('pembayaran.dialog.note', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.banner.subtitle', { amount: fmtRp(total) }));
  return lines;
}

