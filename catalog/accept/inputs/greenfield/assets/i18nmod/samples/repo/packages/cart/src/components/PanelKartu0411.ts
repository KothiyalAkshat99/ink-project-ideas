// cart/components/PanelKartu0411.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKartu0411(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.banner.action"));
  lines.push(t('cart.detail.label'));
  lines.push(t('cart.footer.action', { amount: fmtRp(total) }));
  lines.push(t("cart.detail.hint"));
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  lines.push("pakai t('cart.summary.hint') untuk teks");
  return lines;
}

