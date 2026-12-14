// checkout/components/MenuTabel0177.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuTabel0177(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(
    tp(
      'checkout.count.items',
      items.length,
    ),
  );
  lines.push(t('checkout.summary.title', { amount: fmtRp(total) }));
  lines.push(t("checkout.empty.note", { amount: fmtRp(total) }));
  lines.push(
    tp(
      'checkout.count.items',
      items.length,
    ),
  );
  lines.push(t('checkout.dialog.subtitle', { amount: fmtRp(total) }));
  return lines;
}

