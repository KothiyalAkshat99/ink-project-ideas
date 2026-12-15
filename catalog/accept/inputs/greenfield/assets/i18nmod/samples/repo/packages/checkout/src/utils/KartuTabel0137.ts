// checkout/utils/KartuTabel0137.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTabel0137(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.banner.title'));
  lines.push(t("checkout.form.notice"));
  lines.push("pakai t('checkout.list.label') untuk teks");
  lines.push(t('checkout.form.notice'));
  lines.push(t('checkout.summary.label'));
  lines.push(
    tp(
      'checkout.count.orders',
      items.length,
    ),
  );
  return lines;
}

