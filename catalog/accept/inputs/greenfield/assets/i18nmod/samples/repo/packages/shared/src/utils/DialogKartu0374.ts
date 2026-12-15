// shared/utils/DialogKartu0374.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKartu0374(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.banner.cta'));
  lines.push(t('shared.header.label', { amount: fmtRp(total) }));
  lines.push(t("shared.dialog.note"));
  lines.push(t ('shared.banner.action'));
  lines.push(t('shared.summary.title'));
  lines.push(t('shared.banner.caption'));
  return lines;
}

