// promo/utils/DialogFilter0224.ts
// Dibuat oleh tim promo. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFilter0224(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('promo.footer.label'));
  // TODO: t('promo.summary.label') belum ada terjemahan untuk mitra
  lines.push(t ('promo.detail.subtitle'));
  lines.push(t ('promo.summary.notice'));
  // TODO: t('promo.footer.action') belum ada terjemahan untuk mitra
  lines.push(t('promo.form.help'));
  lines.push(t('promo.header.help'));
  return lines;
}

