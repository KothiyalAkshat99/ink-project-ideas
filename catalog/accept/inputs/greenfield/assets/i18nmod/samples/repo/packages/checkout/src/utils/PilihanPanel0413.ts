// checkout/utils/PilihanPanel0413.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanPanel0413(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.banner.subtitle'));
  lines.push(t("checkout.form.note"));
  lines.push(t('checkout.detail.label'));
  lines.push("pakai t('checkout.form.note') untuk teks");
  lines.push(t('checkout.banner.cta', { amount: fmtRp(total) }));
  return lines;
}

