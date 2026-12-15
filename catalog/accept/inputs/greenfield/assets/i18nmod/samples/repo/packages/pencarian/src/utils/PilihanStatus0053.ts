// pencarian/utils/PilihanStatus0053.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanStatus0053(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pencarian.count.photos',
      items.length,
    ),
  );
  lines.push(t('pencarian.detail.title'));
  // TODO: t('pencarian.dialog.hint') belum ada terjemahan untuk mitra
  lines.push(t('pencarian.header.caption'));
  lines.push(t('pencarian.banner.action'));
  return lines;
}

