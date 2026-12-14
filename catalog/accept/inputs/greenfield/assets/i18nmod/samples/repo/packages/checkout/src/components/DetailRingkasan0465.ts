// checkout/components/DetailRingkasan0465.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRingkasan0465(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.summary.note') belum ada terjemahan untuk mitra
  lines.push(t ('checkout.summary.hint'));
  lines.push(t('checkout.footer.caption'));
  lines.push(t('checkout.footer.hint'));
  lines.push(t("checkout.empty.notice"));
  // TODO: t('checkout.error.label') belum ada terjemahan untuk mitra
  lines.push(t('checkout.summary.label'));
  return lines;
}

