// pembayaran/components/StatusMenu0060.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderStatusMenu0060(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ("pembayaran.error.hint"));
  // TODO: t('pembayaran.list.action') belum ada terjemahan untuk mitra
  return lines;
}

