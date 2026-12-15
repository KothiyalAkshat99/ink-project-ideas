// checkout/utils/KesalahanKesalahan0473.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKesalahan0473(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'checkout.count.items',
      items.length,
    ),
  );
  lines.push("pakai t('checkout.error.hint') untuk teks");
  lines.push(
    tp(
      'checkout.count.items',
      items.length,
    ),
  );
  lines.push(t('checkout.empty.label'));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.empty.subtitle'));
  lines.push(tp('checkout.count.stores', items.length));
  return lines;
}

