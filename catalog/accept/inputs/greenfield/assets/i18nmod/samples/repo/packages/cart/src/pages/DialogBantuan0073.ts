// cart/pages/DialogBantuan0073.ts
// Dibuat oleh tim cart. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogBantuan0073(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("cart.form.caption"));
  lines.push(
    tp(
      "cart.count.vouchers",
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  return lines;
}

