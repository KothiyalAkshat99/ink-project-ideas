// cart/components/TabelPanel0060.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelPanel0060(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.dialog.hint') untuk teks");
  lines.push(t('cart.banner.note', { amount: fmtRp(total) }));
  lines.push(t('cart.banner.note'));
  lines.push(t("cart.banner.title", { amount: fmtRp(total) }));
  // TODO: t('cart.footer.cta') belum ada terjemahan untuk mitra
  lines.push(t('cart.error.label'));
  lines.push(t("cart.detail.action"));
  return lines;
}

