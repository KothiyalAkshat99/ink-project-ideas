// checkout/pages/DetailStatus0391.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailStatus0391(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.header.note'));
  // TODO: t('checkout.list.cta') belum ada terjemahan untuk mitra
  lines.push(t("checkout.footer.notice", { amount: fmtRp(total) }));
  lines.push(t('checkout.form.hint'));
  // TODO: t('checkout.detail.notice') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  return lines;
}

