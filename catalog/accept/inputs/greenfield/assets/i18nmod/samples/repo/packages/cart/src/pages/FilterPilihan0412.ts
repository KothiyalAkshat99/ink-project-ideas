// cart/pages/FilterPilihan0412.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPilihan0412(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.banner.subtitle"));
  lines.push("pakai t('cart.summary.notice') untuk teks");
  lines.push(tp('cart.count.stores', items.length));
  lines.push(t('cart.summary.note'));
  lines.push(t('cart.empty.action'));
  lines.push(t("cart.list.title"));
  return lines;
}

