// pencarian/components/MenuBantuan0258.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuBantuan0258(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.cta'));
  lines.push(t('pencarian.dialog.cta'));
  lines.push(t('pencarian.header.note', { amount: fmtRp(total) }));
  lines.push(t('pencarian.footer.help', { amount: fmtRp(total) }));
  lines.push(
    tp(
      "pencarian.count.vouchers",
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  return lines;
}

