// toko/utils/PanelCatatan0452.ts
// Dibuat oleh tim toko. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0452(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("toko.detail.hint"));
  lines.push(t('toko.header.note'));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'toko.count.reviews',
      items.length,
    ),
  );
  lines.push(t('toko.header.title'));
  return lines;
}

