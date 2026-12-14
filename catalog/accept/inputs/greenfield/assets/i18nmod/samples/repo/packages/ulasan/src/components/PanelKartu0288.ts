// ulasan/components/PanelKartu0288.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelKartu0288(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.detail.label'));
  lines.push(tracker.t('klik'));
  lines.push(
    tp(
      'ulasan.count.items',
      items.length,
    ),
  );
  lines.push(t('ulasan.form.title'));
  lines.push(t("ulasan.detail.action"));
  lines.push(t('ulasan.list.cta', { amount: fmtRp(total) }));
  return lines;
}

