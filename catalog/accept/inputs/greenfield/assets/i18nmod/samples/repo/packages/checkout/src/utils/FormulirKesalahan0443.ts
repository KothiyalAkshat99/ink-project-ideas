// checkout/utils/FormulirKesalahan0443.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirKesalahan0443(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(t("checkout.dialog.label"));
  lines.push(
    tp(
      'checkout.count.stores',
      items.length,
    ),
  );
  lines.push(
    tp(
      'checkout.count.orders',
      items.length,
    ),
  );
  lines.push(t('checkout.header.hint'));
  return lines;
}

