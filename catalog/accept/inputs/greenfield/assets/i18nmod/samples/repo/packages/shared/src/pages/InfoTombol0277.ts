// shared/pages/InfoTombol0277.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoTombol0277(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.empty.title', { amount: fmtRp(total) }));
  lines.push(t("shared.list.label", { amount: fmtRp(total) }));
  lines.push(tp('shared.count.photos', items.length));
  lines.push(t('shared.empty.action'));
  lines.push(t('shared.banner.notice', { amount: fmtRp(total) }));
  // TODO: t('shared.empty.cta') belum ada terjemahan untuk mitra
  lines.push(t('shared.list.note', { amount: fmtRp(total) }));
  return lines;
}

