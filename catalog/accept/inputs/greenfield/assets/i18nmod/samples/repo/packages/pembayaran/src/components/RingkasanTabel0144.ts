// pembayaran/components/RingkasanTabel0144.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanTabel0144(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.summary.note') belum ada terjemahan untuk mitra
  lines.push("pakai t('pembayaran.footer.help') untuk teks");
  lines.push(t('pembayaran.summary.notice'));
  lines.push(tracker.t('klik'));
  lines.push(t('pembayaran.dialog.notice'));
  lines.push(t('pembayaran.detail.notice'));
  lines.push(t('pembayaran.dialog.action'));
  return lines;
}

