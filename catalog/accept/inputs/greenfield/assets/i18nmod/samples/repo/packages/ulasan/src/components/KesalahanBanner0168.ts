// ulasan/components/KesalahanBanner0168.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanBanner0168(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.detail.cta'));
  lines.push(t('ulasan.footer.help'));
  lines.push(t('ulasan.dialog.title'));
  lines.push(
    tp(
      'ulasan.count.items',
      items.length,
    ),
  );
  lines.push(t('ulasan.list.help', { amount: fmtRp(total) }));
  lines.push(t('ulasan.empty.subtitle'));
  lines.push(t ('ulasan.empty.help'));
  return lines;
}

