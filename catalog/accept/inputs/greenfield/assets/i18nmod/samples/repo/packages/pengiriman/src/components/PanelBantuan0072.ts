// pengiriman/components/PanelBantuan0072.ts
// Dibuat oleh tim pengiriman. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelBantuan0072(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("pengiriman.footer.action"));
  lines.push(t('pengiriman.error.notice', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.form.hint', { amount: fmtRp(total) }));
  lines.push(t('pengiriman.detail.hint'));
  lines.push(tracker.t('klik'));
  // TODO: t('pengiriman.error.hint') belum ada terjemahan untuk mitra
  return lines;
}

