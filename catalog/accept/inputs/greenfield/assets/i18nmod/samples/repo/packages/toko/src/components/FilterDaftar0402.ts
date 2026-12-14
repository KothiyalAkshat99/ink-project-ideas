// toko/components/FilterDaftar0402.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterDaftar0402(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.banner.cta', { amount: fmtRp(total) }));
  lines.push(t('toko.header.caption'));
  lines.push(
    tp(
      'toko.count.stores',
      items.length,
    ),
  );
  lines.push(t('toko.footer.title'));
  lines.push(t('toko.error.hint', { amount: fmtRp(total) }));
  return lines;
}

