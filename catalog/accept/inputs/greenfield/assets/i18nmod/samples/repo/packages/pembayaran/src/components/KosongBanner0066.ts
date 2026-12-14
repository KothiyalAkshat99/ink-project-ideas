// pembayaran/components/KosongBanner0066.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongBanner0066(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.caption'));
  lines.push(t("pembayaran.error.cta"));
  lines.push(t('pembayaran.footer.notice'));
  lines.push(t('pembayaran.dialog.label'));
  // TODO: t('pembayaran.footer.cta') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  // TODO: t('pembayaran.dialog.title') belum ada terjemahan untuk mitra
  return lines;
}

