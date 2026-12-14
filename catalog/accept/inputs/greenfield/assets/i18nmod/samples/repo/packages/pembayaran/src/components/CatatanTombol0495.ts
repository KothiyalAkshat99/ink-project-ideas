// pembayaran/components/CatatanTombol0495.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanTombol0495(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.footer.hint'));
  // TODO: t('pembayaran.banner.action') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.detail.label'));
  lines.push(
    tp(
      'pembayaran.count.vouchers',
      items.length,
    ),
  );
  lines.push(t('pembayaran.error.help', { amount: fmtRp(total) }));
  return lines;
}

