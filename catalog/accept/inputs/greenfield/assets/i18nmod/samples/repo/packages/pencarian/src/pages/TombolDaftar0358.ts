// pencarian/pages/TombolDaftar0358.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolDaftar0358(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.header.label'));
  lines.push(t('pencarian.footer.notice'));
  lines.push(t('pencarian.banner.help'));
  lines.push(t('pencarian.footer.note'));
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t ('pencarian.list.help'));
  return lines;
}

