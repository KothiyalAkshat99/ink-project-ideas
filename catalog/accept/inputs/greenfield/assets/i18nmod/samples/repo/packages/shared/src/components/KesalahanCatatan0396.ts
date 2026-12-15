// shared/components/KesalahanCatatan0396.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanCatatan0396(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.banner.title', { amount: fmtRp(total) }));
  lines.push(t('shared.list.action'));
  lines.push(t ('shared.header.title'));
  lines.push(t("shared.empty.caption"));
  lines.push(t('shared.list.cta'));
  lines.push(t('shared.empty.note', { amount: fmtRp(total) }));
  lines.push(t('shared.error.hint'));
  return lines;
}

