// checkout/utils/KesalahanFilter0074.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanFilter0074(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.label'));
  lines.push(t('checkout.error.subtitle'));
  lines.push("pakai t('checkout.empty.subtitle') untuk teks");
  lines.push(t('checkout.list.action', { amount: fmtRp(total) }));
  lines.push(tp('checkout.count.vouchers', items.length));
  // TODO: t('checkout.summary.cta') belum ada terjemahan untuk mitra
  lines.push(t("checkout.list.subtitle"));
  return lines;
}

