// pengiriman/components/FilterFormulir0405.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterFormulir0405(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.dialog.label", { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.cta', { amount: fmtRp(total) }));
  // TODO: t('pengiriman.form.hint') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(t('pengiriman.summary.action'));
  lines.push(t('pengiriman.summary.title'));
  return lines;
}

