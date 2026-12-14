// pembayaran/utils/PilihanDetail0191.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanDetail0191(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.subtitle'));
  lines.push(t ('pembayaran.detail.help'));
  lines.push(
    tp(
      'pembayaran.count.vouchers',
      items.length,
    ),
  );
  lines.push(tp('pembayaran.count.items', items.length));
  // TODO: t('pembayaran.footer.hint') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.banner.notice"));
  lines.push(t("pembayaran.header.subtitle"));
  return lines;
}

