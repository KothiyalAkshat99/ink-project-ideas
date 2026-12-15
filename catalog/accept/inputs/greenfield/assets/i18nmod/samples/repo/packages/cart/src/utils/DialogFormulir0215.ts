// cart/utils/DialogFormulir0215.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogFormulir0215(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('cart.list.title'));
  // TODO: t('cart.dialog.cta') belum ada terjemahan untuk mitra
  lines.push(t ('cart.form.action'));
  lines.push(t("cart.empty.caption", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  return lines;
}

