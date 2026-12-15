// pencarian/pages/MenuBantuan0412.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuBantuan0412(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pencarian.count.reviews',
      items.length,
    ),
  );
  lines.push(
    tp(
      'pencarian.count.orders',
      items.length,
    ),
  );
  lines.push(t("pencarian.error.caption", { amount: fmtRp(total) }));
  lines.push(t('pencarian.header.caption', { amount: fmtRp(total) }));
  // TODO: t('pencarian.summary.action') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.empty.note', { amount: fmtRp(total) }));
  return lines;
}

