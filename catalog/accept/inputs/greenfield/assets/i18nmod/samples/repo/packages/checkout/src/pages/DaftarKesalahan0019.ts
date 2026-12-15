// checkout/pages/DaftarKesalahan0019.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarKesalahan0019(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.footer.cta'));
  lines.push(t ('checkout.list.help'));
  lines.push(t('checkout.summary.subtitle'));
  lines.push(t("checkout.summary.label", { amount: fmtRp(total) }));
  return lines;
}

