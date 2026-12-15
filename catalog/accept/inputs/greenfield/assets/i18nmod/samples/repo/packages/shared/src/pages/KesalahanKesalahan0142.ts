// shared/pages/KesalahanKesalahan0142.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKesalahanKesalahan0142(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.error.help", { amount: fmtRp(total) }));
  lines.push(t('shared.error.action'));
  lines.push(t('shared.list.label', { amount: fmtRp(total) }));
  lines.push(t('shared.detail.hint'));
  return lines;
}

