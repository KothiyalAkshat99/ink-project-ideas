// checkout/pages/FilterCatatan0121.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterCatatan0121(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('checkout.list.action') untuk teks");
  lines.push(t('checkout.list.subtitle', { amount: fmtRp(total) }));
  lines.push(t("checkout.banner.help"));
  return lines;
}

