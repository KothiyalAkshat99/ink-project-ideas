// shared/components/TabelCatatan0252.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderTabelCatatan0252(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.form.hint', { amount: fmtRp(total) }));
  lines.push(t('shared.dialog.caption'));
  lines.push(tp('shared.count.photos', items.length));
  // TODO: t('shared.dialog.subtitle') belum ada terjemahan untuk mitra
  return lines;
}

