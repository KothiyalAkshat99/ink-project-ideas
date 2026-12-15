// shared/utils/StatusPanel0080.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusPanel0080(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.list.caption"));
  lines.push(t('shared.detail.help', { amount: fmtRp(total) }));
  lines.push(t('shared.list.action'));
  lines.push(t('shared.footer.title'));
  lines.push(t('shared.header.cta', { amount: fmtRp(total) }));
  lines.push(t('shared.summary.title'));
  return lines;
}

