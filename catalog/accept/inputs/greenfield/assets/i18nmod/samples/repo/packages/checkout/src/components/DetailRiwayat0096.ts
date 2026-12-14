// checkout/components/DetailRiwayat0096.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailRiwayat0096(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('checkout.summary.notice') belum ada terjemahan untuk mitra
  lines.push(t('checkout.dialog.note'));
  lines.push(t('checkout.detail.note'));
  lines.push(t('checkout.form.notice', { amount: fmtRp(total) }));
  lines.push(t('checkout.banner.label', { amount: fmtRp(total) }));
  lines.push(t('checkout.form.title'));
  lines.push(t('checkout.summary.notice'));
  return lines;
}

