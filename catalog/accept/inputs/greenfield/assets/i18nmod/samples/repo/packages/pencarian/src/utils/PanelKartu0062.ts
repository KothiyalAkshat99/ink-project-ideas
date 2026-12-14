// pencarian/utils/PanelKartu0062.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKartu0062(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'pencarian.count.stores',
      items.length,
    ),
  );
  lines.push(t('pencarian.dialog.action'));
  lines.push(tp('pencarian.count.items', items.length));
  lines.push(t('pencarian.header.note', { amount: fmtRp(total) }));
  lines.push(t("pencarian.list.title"));
  lines.push(t('pencarian.header.note'));
  return lines;
}

