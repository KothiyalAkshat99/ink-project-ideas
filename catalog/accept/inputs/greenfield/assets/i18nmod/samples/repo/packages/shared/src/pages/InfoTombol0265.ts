// shared/pages/InfoTombol0265.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTombol0265(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('shared.error.hint') belum ada terjemahan untuk mitra
  lines.push(t('shared.summary.action', { amount: fmtRp(total) }));
  lines.push(t('shared.empty.note'));
  lines.push(t("shared.banner.action", { amount: fmtRp(total) }));
  lines.push(t('shared.empty.hint'));
  lines.push(t("shared.list.label"));
  lines.push(t('shared.form.hint', { amount: fmtRp(total) }));
  return lines;
}

