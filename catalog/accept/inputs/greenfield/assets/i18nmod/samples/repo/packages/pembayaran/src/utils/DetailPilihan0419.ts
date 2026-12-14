// pembayaran/utils/DetailPilihan0419.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailPilihan0419(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.header.notice'));
  lines.push(t('pembayaran.form.notice'));
  lines.push(t('pembayaran.empty.action'));
  // TODO: t('pembayaran.summary.help') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.banner.note"));
  lines.push(t('pembayaran.dialog.cta'));
  return lines;
}

