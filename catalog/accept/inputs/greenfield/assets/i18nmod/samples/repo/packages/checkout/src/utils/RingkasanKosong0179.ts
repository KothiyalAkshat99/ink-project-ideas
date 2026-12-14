// checkout/utils/RingkasanKosong0179.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanKosong0179(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('checkout.form.cta'));
  lines.push(t('checkout.footer.subtitle', { amount: fmtRp(total) }));
  lines.push(t('checkout.detail.note', { amount: fmtRp(total) }));
  lines.push(t('checkout.form.hint', { amount: fmtRp(total) }));
  lines.push(t("checkout.summary.note"));
  return lines;
}

