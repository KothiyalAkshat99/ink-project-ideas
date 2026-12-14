// promo/utils/DialogKesalahan0278.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKesalahan0278(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.summary.caption'));
  lines.push(t('promo.form.note'));
  lines.push(t('promo.summary.caption'));
  lines.push(t("promo.dialog.notice"));
  return lines;
}

