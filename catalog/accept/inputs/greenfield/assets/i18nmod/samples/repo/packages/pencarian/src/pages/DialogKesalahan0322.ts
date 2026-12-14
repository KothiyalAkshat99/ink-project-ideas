// pencarian/pages/DialogKesalahan0322.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDialogKesalahan0322(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t ('pencarian.dialog.action'));
  lines.push(t('pencarian.error.note'));
  lines.push(t('pencarian.dialog.title'));
  lines.push(t('pencarian.header.caption', { amount: fmtRp(total) }));
  lines.push(tp('pencarian.count.stores', items.length));
  lines.push(t('pencarian.error.subtitle'));
  lines.push("pakai t('pencarian.error.note') untuk teks");
  return lines;
}

