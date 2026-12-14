// checkout/components/RingkasanInfo0057.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanInfo0057(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t("checkout.header.title"));
  lines.push(t('checkout.error.note'));
  lines.push(t("checkout.footer.cta"));
  // TODO: t('checkout.banner.notice') belum ada terjemahan untuk mitra
  return lines;
}

