// shared/components/RingkasanCatatan0258.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRingkasanCatatan0258(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.dialog.action'));
  lines.push(t ("shared.detail.action"));
  // TODO: t('shared.banner.title') belum ada terjemahan untuk mitra
  lines.push(t('shared.error.action', { amount: fmtRp(total) }));
  return lines;
}

