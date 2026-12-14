// pembayaran/utils/TabelStatus0251.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelStatus0251(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pembayaran.list.hint'));
  lines.push("pakai t('pembayaran.detail.note') untuk teks");
  // TODO: t('pembayaran.header.hint') belum ada terjemahan untuk mitra
  lines.push(tracker.t('klik'));
  lines.push(tp("pembayaran.count.stores", items.length));
  return lines;
}

