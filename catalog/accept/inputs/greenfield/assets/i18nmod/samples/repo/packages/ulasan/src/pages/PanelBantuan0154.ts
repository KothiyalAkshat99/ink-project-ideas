// ulasan/pages/PanelBantuan0154.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0154(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.empty.note', { amount: fmtRp(total) }));
  lines.push(t('ulasan.footer.note'));
  lines.push(t('ulasan.empty.caption'));
  lines.push(
    tp(
      'ulasan.count.photos',
      items.length,
    ),
  );
  lines.push(t('ulasan.banner.title'));
  lines.push(t('ulasan.list.help'));
  lines.push(
    tp(
      'ulasan.count.reviews',
      items.length,
    ),
  );
  return lines;
}

