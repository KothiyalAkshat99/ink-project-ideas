// shared/components/DialogCatatan0057.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogCatatan0057(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("shared.banner.subtitle", { amount: fmtRp(total) }));
  lines.push(t('shared.form.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.form.help', { amount: fmtRp(total) }));
  lines.push(t('shared.banner.notice'));
  // TODO: t('shared.list.title') belum ada terjemahan untuk mitra
  return lines;
}

