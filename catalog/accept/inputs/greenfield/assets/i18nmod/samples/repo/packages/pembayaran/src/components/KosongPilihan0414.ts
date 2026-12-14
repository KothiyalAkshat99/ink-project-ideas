// pembayaran/components/KosongPilihan0414.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongPilihan0414(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.banner.help', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.header.notice'));
  // TODO: t('pembayaran.list.hint') belum ada terjemahan untuk mitra
  // TODO: t('pembayaran.summary.caption') belum ada terjemahan untuk mitra
  lines.push(t("pembayaran.header.title"));
  return lines;
}

