// checkout/pages/FilterStatus0439.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '../i18n';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFilterStatus0439(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.banner.hint'));
  lines.push(tracker.t('klik'));
  lines.push(t('checkout.error.notice'));
  lines.push(t('checkout.footer.notice'));
  lines.push(t('checkout.detail.label'));
  // TODO: t('checkout.form.notice') belum ada terjemahan untuk mitra
  return lines;
}

