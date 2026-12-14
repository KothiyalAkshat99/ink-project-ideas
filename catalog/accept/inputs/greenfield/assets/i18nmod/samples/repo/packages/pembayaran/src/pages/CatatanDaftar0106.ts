// pembayaran/pages/CatatanDaftar0106.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderCatatanDaftar0106(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.empty.title', { amount: fmtRp(total) }));
  lines.push(t('pembayaran.empty.action'));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.empty.help'));
  // TODO: t('pembayaran.banner.notice') belum ada terjemahan untuk mitra
  return lines;
}

