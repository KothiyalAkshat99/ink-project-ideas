// shared/components/DetailCatatan0324.ts
// Dibuat oleh tim shared. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDetailCatatan0324(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('shared.header.title'));
  lines.push(t('shared.footer.notice'));
  lines.push(tp('shared.count.orders', items.length));
  lines.push(t('shared.detail.note'));
  return lines;
}

