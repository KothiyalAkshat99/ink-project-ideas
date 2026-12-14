// ulasan/utils/DaftarCatatan0104.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarCatatan0104(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.header.help'));
  lines.push(t('ulasan.list.note'));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'ulasan.count.photos',
      items.length,
    ),
  );
  return lines;
}

