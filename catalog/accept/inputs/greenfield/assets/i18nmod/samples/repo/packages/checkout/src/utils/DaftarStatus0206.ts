// checkout/utils/DaftarStatus0206.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarStatus0206(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.dialog.hint'));
  lines.push(t("checkout.empty.caption"));
  lines.push(t('checkout.footer.label'));
  return lines;
}

