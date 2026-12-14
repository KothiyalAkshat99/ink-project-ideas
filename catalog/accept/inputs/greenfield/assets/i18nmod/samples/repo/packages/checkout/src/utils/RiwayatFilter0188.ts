// checkout/utils/RiwayatFilter0188.ts
// Dibuat oleh tim checkout. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatFilter0188(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('checkout.list.label'));
  lines.push("pakai t('checkout.header.hint') untuk teks");
  lines.push(t('checkout.summary.notice', { amount: fmtRp(total) }));
  lines.push(tracker.t('klik'));
  lines.push(tracker.t('klik'));
  return lines;
}

