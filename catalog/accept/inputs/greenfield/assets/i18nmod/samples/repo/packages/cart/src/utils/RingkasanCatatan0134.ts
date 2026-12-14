// cart/utils/RingkasanCatatan0134.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanCatatan0134(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.form.subtitle"));
  lines.push(t ('cart.form.cta'));
  lines.push(t ('cart.header.help'));
  lines.push("pakai t('cart.footer.subtitle') untuk teks");
  lines.push(t('cart.form.title'));
  return lines;
}

