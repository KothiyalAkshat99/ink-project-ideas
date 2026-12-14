// checkout/utils/FilterKesalahan0314.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterKesalahan0314(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.form.hint", { amount: fmtRp(total) }));
  lines.push(t('checkout.empty.help'));
  lines.push("pakai t('checkout.dialog.subtitle') untuk teks");
  return lines;
}

