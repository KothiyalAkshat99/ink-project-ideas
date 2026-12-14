// cart/utils/StatusKartu0386.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusKartu0386(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  lines.push("pakai t('cart.footer.note') untuk teks");
  lines.push(t('cart.detail.label', { amount: fmtRp(total) }));
  lines.push(t('cart.summary.label', { amount: fmtRp(total) }));
  lines.push(t("cart.list.help"));
  return lines;
}

