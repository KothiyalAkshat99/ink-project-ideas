// cart/pages/DialogRingkasan0160.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogRingkasan0160(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('cart.list.help') untuk teks");
  lines.push(t("cart.summary.caption"));
  lines.push(t ('cart.summary.note'));
  lines.push(t('cart.summary.action'));
  lines.push(t("cart.form.notice"));
  lines.push(t('cart.detail.title'));
  return lines;
}

