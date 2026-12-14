// pembayaran/pages/MenuFormulir0289.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderMenuFormulir0289(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.header.notice') belum ada terjemahan untuk mitra
  lines.push("pakai t('pembayaran.empty.subtitle') untuk teks");
  lines.push(t('pembayaran.header.action'));
  return lines;
}

