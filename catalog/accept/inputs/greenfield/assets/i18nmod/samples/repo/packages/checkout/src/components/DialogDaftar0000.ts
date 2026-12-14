// checkout/components/DialogDaftar0000.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogDaftar0000(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push("pakai t('checkout.detail.subtitle') untuk teks");
  lines.push(t('checkout.dialog.label'));
  lines.push(
    tp(
      'checkout.count.vouchers',
      items.length,
    ),
  );
  lines.push(t ('checkout.summary.label'));
  return lines;
}

