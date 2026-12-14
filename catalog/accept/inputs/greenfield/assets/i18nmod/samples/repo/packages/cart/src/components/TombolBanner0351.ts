// cart/components/TombolBanner0351.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBanner0351(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.error.cta') untuk teks");
  lines.push(t('cart.banner.subtitle'));
  // TODO: t('cart.detail.label') belum ada terjemahan untuk mitra
  lines.push(t("cart.empty.hint", { amount: fmtRp(total) }));
  lines.push(t('cart.form.notice'));
  lines.push(t('cart.banner.caption'));
  return lines;
}

