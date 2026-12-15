// checkout/pages/TabelTabel0484.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelTabel0484(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.header.caption'));
  lines.push(t('checkout.footer.notice'));
  lines.push(
    tp(
      "checkout.count.reviews",
      items.length,
    ),
  );
  return lines;
}

