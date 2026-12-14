// pencarian/components/PanelDaftar0438.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelDaftar0438(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t("pencarian.form.notice", { amount: fmtRp(total) }));
  lines.push(t("pencarian.empty.hint", { amount: fmtRp(total) }));
  lines.push(t('pencarian.form.notice', { amount: fmtRp(total) }));
  lines.push(
    tp(
      'pencarian.count.vouchers',
      items.length,
    ),
  );
  return lines;
}

