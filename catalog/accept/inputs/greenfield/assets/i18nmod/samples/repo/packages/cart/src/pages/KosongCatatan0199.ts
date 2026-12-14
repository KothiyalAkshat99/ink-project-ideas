// cart/pages/KosongCatatan0199.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongCatatan0199(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.empty.cta') untuk teks");
  lines.push(t('cart.list.caption'));
  lines.push(t("cart.dialog.hint"));
  lines.push(t('cart.header.action'));
  lines.push(tp("cart.count.photos", items.length));
  return lines;
}

