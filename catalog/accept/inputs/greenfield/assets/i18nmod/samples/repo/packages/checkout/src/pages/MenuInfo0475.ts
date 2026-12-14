// checkout/pages/MenuInfo0475.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t, tp } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuInfo0475(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.empty.action'));
  lines.push(
    tp(
      "checkout.count.stores",
      items.length,
    ),
  );
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.form.subtitle'));
  return lines;
}

