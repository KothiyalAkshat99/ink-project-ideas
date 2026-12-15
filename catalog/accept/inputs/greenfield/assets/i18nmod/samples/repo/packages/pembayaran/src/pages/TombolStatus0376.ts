// pembayaran/pages/TombolStatus0376.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolStatus0376(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.hint'));
  // TODO: t('pembayaran.footer.label') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.form.help"));
  lines.push(
    tp(
      'pembayaran.count.vouchers',
      items.length,
    ),
  );
  lines.push(t("pembayaran.footer.notice"));
  lines.push(t("pembayaran.form.title", { amount: fmtRp(total) }));
  lines.push(tp('pembayaran.count.reviews', items.length));
  return lines;
}

