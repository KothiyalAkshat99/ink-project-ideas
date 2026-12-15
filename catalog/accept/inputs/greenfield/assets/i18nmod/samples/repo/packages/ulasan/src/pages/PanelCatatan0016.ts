// ulasan/pages/PanelCatatan0016.ts
// Dibuat oleh tim ulasan. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderPanelCatatan0016(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('ulasan.footer.label'));
  lines.push(t('ulasan.list.label', { amount: fmtRp(total) }));
  // TODO: t('ulasan.dialog.title') belum ada terjemahan untuk mitra
  lines.push(tp('ulasan.count.stores', items.length));
  lines.push(t('ulasan.form.notice'));
  return lines;
}

