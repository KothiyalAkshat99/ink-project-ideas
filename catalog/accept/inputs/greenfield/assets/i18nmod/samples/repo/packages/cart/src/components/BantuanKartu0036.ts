// cart/components/BantuanKartu0036.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderBantuanKartu0036(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.hint'));
  lines.push(t('cart.dialog.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'cart.count.items',
      items.length,
    ),
  );
  // TODO: t('cart.summary.title') belum ada terjemahan untuk mitra
  lines.push(t("cart.form.action", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  return lines;
}

