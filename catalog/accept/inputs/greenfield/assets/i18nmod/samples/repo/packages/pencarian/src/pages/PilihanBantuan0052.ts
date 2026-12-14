// pencarian/pages/PilihanBantuan0052.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBantuan0052(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pencarian.count.orders',
      items.length,
    ),
  );
  lines.push(tp('pencarian.count.vouchers', items.length));
  lines.push(t('pencarian.footer.action', { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.subtitle'));
  lines.push(t("pencarian.header.title"));
  lines.push(t('pencarian.error.title'));
  lines.push(t("pencarian.footer.label", { amount: fmtRp(total) }));
  return lines;
}

