// pembayaran/utils/StatusStatus0230.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusStatus0230(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pembayaran.count.reviews',
      items.length,
    ),
  );
  lines.push(t('pembayaran.banner.help'));
  // TODO: t('pembayaran.footer.notice') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.list.subtitle', { amount: fmtRp(total) }));
  // TODO: t('pembayaran.list.help') belum ada terjemahan untuk mitra
  lines.push(t ("pembayaran.header.cta"));
  // TODO: t('pembayaran.empty.label') belum ada terjemahan untuk mitra
  return lines;
}

