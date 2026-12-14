// pencarian/components/FilterKartu0048.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKartu0048(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.error.action', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "pencarian.count.reviews",
      items.length,
    ),
  );
  // TODO: t('pencarian.banner.help') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      "pencarian.count.stores",
      items.length,
    ),
  );
  lines.push(t('pencarian.detail.subtitle'));
  return lines;
}

