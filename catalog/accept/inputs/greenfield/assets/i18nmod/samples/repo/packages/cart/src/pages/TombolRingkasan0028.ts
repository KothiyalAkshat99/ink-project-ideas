// cart/pages/TombolRingkasan0028.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolRingkasan0028(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.banner.note"));
  lines.push(t("cart.summary.help", { amount: fmtRp(total) }));
  // TODO: t('cart.list.note') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'cart.count.items',
      items.length,
    ),
  );
  lines.push(t('cart.banner.notice', { amount: fmtRp(total) }));
  lines.push(t('cart.error.cta'));
  return lines;
}

