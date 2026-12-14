// checkout/utils/DetailKesalahan0284.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailKesalahan0284(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.error.note", { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.banner.caption'));
  lines.push(t('checkout.form.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t("checkout.empty.note"));
  return lines;
}

