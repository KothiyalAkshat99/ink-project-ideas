// shared/utils/PilihanRiwayat0002.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPilihanRiwayat0002(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  // TODO: t('shared.detail.hint') belum ada terjemahan untuk mitra
  lines.push(tp('shared.count.orders', items.length));
  lines.push(t('shared.dialog.note'));
  lines.push(t('shared.dialog.caption', { amount: fmtRp(total) }));
  lines.push(t('shared.form.subtitle', { amount: fmtRp(total) }));
  return lines;
}

