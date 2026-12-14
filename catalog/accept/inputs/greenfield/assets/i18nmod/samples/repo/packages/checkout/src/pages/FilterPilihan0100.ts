// checkout/pages/FilterPilihan0100.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterPilihan0100(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.banner.title'));
  lines.push(
    tp(
      'checkout.count.stores',
      items.length,
    ),
  );
  lines.push("pakai t('checkout.form.label') untuk teks");
  lines.push(
    tp(
      'checkout.count.reviews',
      items.length,
    ),
  );
  lines.push(t('checkout.dialog.label'));
  return lines;
}

