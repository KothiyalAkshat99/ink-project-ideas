// toko/pages/RingkasanPanel0061.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanPanel0061(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      "toko.count.stores",
      items.length,
    ),
  );
  lines.push(t('toko.footer.hint'));
  lines.push(t('toko.footer.title'));
  lines.push(t('toko.header.action'));
  lines.push(tp("toko.count.items", items.length));
  lines.push(t('toko.detail.cta', { amount: fmtRp(total) }));
  return lines;
}

