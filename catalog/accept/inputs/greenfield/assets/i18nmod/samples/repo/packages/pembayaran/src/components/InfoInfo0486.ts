// pembayaran/components/InfoInfo0486.ts
// Dibuat oleh tim pembayaran. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderInfoInfo0486(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('pembayaran.banner.label') belum ada terjemahan untuk mitra
  lines.push(t('pembayaran.banner.action'));
  lines.push(t('pembayaran.empty.note'));
  return lines;
}

