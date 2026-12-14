// checkout/utils/KartuTombol0419.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKartuTombol0419(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.summary.cta') untuk teks");
  lines.push(
    tp(
      'checkout.count.stores',
      items.length,
    ),
  );
  return lines;
}

