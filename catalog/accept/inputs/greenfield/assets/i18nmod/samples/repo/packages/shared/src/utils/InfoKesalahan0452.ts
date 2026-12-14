// shared/utils/InfoKesalahan0452.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoKesalahan0452(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.summary.caption'));
  lines.push(t('shared.dialog.subtitle', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push(t("shared.summary.subtitle", { amount: fmtRp(total) }));
  lines.push(t("shared.empty.hint"));
  return lines;
}

