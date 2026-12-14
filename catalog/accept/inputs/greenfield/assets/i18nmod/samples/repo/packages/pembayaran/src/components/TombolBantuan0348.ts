// pembayaran/components/TombolBantuan0348.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTombolBantuan0348(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.summary.subtitle') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.form.cta', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.form.caption'));
  lines.push(t("pembayaran.empty.hint"));
  lines.push(t('pembayaran.empty.action'));
  lines.push(t('pembayaran.empty.label'));
  return lines;
}

