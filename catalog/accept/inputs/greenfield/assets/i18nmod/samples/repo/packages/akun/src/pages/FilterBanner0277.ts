// akun/pages/FilterBanner0277.ts
// Dibuat oleh tim akun. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterBanner0277(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'akun.count.photos',
      items.length,
    ),
  );
  // TODO: t('akun.error.label') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'akun.count.reviews',
      items.length,
    ),
  );
  // TODO: t('akun.list.note') belum ada terjemahan untuk mitra
  return lines;
}

