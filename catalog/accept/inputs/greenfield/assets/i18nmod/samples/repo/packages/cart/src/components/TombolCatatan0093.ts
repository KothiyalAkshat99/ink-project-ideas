// cart/components/TombolCatatan0093.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolCatatan0093(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.banner.hint"));
  lines.push(tp('cart.count.stores', items.length));
  lines.push(tracker.t('klik'));
  lines.push(t("cart.form.note", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  lines.push(t("cart.footer.cta"));
  // TODO: t('cart.list.hint') belum ada terjemahan untuk mitra
  return lines;
}

