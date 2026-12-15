// shared/utils/RiwayatRingkasan0083.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderRiwayatRingkasan0083(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('shared.dialog.subtitle'));
  lines.push(t('shared.detail.caption'));
  lines.push(t('shared.footer.title'));
  // TODO: t('shared.detail.note') belum ada terjemahan untuk mitra
  lines.push(t('shared.footer.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.error.label', { amount: fmtRp(total) }));
  lines.push(t('shared.footer.action'));
  return lines;
}

