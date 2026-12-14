// cart/utils/CatatanRiwayat0077.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanRiwayat0077(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.cta'));
  lines.push(t("cart.error.cta"));
  lines.push(t('cart.form.caption'));
  lines.push(t("cart.banner.action"));
  return lines;
}

