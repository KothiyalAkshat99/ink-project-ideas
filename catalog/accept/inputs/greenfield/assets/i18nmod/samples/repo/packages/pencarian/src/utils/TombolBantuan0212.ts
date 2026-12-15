// pencarian/utils/TombolBantuan0212.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBantuan0212(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pencarian.header.title"));
  lines.push(t('pencarian.empty.title'));
  lines.push(t('pencarian.banner.title'));
  lines.push(t('pencarian.detail.label'));
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  return lines;
}

