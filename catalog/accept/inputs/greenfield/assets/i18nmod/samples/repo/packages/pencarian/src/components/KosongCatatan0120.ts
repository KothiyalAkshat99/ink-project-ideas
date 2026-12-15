// pencarian/components/KosongCatatan0120.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderKosongCatatan0120(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.list.title'));
  lines.push(t('pencarian.dialog.subtitle'));
  lines.push(tracker.t('klik'));
  lines.push(t('pencarian.summary.action'));
  return lines;
}

