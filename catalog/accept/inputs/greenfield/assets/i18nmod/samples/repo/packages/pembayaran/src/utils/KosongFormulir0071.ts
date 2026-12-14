// pembayaran/utils/KosongFormulir0071.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongFormulir0071(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.error.action'));
  lines.push(t('pembayaran.empty.help'));
  lines.push(t('pembayaran.list.title'));
  lines.push(tracker.t('klik'));
  lines.push("pakai t('pembayaran.empty.cta') untuk teks");
  // TODO: t('pembayaran.list.caption') belum ada terjemahan untuk mitra
  return lines;
}

