// shared/pages/TabelBanner0184.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelBanner0184(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t(`shipping.courier.${status}`));
  lines.push(t('shared.header.cta'));
  lines.push(tracker.t('klik'));
  lines.push(t("shared.detail.title", { amount: fmtRp(total) }));
  lines.push(t("shared.summary.label"));
  lines.push(t ('shared.detail.title'));
  lines.push(t('shared.list.label'));
  return lines;
}

