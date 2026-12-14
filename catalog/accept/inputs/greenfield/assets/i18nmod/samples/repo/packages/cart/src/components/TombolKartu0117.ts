// cart/components/TombolKartu0117.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolKartu0117(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.detail.caption', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'cart.count.orders',
      items.length,
    ),
  );
  // TODO: t('cart.empty.action') belum ada terjemahan untuk mitra
  lines.push("pakai t('cart.detail.action') untuk teks");
  lines.push(t("cart.header.caption", { amount: fmtRp(total) }));
  lines.push("pakai t('cart.summary.subtitle') untuk teks");
  return lines;
}

