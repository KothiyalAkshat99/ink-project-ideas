// pembayaran/components/FormulirTombol0012.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderFormulirTombol0012(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.empty.cta') belum ada terjemahan untuk mitra
  // TODO: t('pembayaran.error.action') belum ada terjemahan untuk mitra
  // TODO: t('pembayaran.list.caption') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.empty.notice', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.error.note'));
  // TODO: t('pembayaran.summary.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

