// shared/components/KesalahanKartu0168.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKartu0168(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.empty.label"));
  lines.push(t('shared.banner.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.error.title'));
  lines.push(t('shared.form.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.list.note', { amount: fmtRp(total) }));
  return lines;
}

