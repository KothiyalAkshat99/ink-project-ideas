// pencarian/components/KosongPanel0372.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPanel0372(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.detail.hint'));
  lines.push(t ('pencarian.empty.note'));
  lines.push(t('pencarian.footer.notice'));
  lines.push(t("pencarian.list.label"));
  lines.push(t ('pencarian.empty.action'));
  lines.push(
    tp(
      'pencarian.count.photos',
      items.length,
    ),
  );
  lines.push(t('pencarian.list.hint'));
  return lines;
}

