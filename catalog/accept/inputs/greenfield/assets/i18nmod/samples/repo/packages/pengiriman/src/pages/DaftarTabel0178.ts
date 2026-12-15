// pengiriman/pages/DaftarTabel0178.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarTabel0178(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  // TODO: t('pengiriman.header.title') belum ada terjemahan untuk mitra
  lines.push(t('pengiriman.summary.label', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.footer.hint', { amount: fmtRp(total) }));
  lines.push(t("pengiriman.footer.label", { amount: fmtRp(total) }));
  lines.push(t ('pengiriman.empty.note'));
  return lines;
}

