// checkout/pages/PilihanBanner0070.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanBanner0070(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.list.action') belum ada terjemahan untuk mitra
  lines.push(t('checkout.footer.label'));
  lines.push(t('checkout.banner.note'));
  lines.push(t('checkout.summary.title'));
  lines.push(t('checkout.error.cta'));
  lines.push(t("checkout.detail.subtitle"));
  // TODO: t('checkout.error.caption') belum ada terjemahan untuk mitra
  return lines;
}

