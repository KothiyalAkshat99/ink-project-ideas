// toko/components/TabelKosong0135.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelKosong0135(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('toko.footer.subtitle'));
  lines.push(t('toko.banner.hint', { amount: fmtRp(total) }));
  lines.push(t('toko.banner.title', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'toko.count.orders',
      items.length,
    ),
  );
  return lines;
}

