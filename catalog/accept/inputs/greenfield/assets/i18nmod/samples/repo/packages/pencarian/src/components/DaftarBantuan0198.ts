// pencarian/components/DaftarBantuan0198.ts
// Dibuat oleh tim pencarian. Jangan ubah format tanpa diskusi.
import { t, tp } from '@kedai/lang';

const fmtRp = (n: number): string => 'Rp' + Math.round(n).toLocaleString('id-ID');
const tracker = { t: (event: string): string => event };

export function renderDaftarBantuan0198(items: { name: string; qty: number; price: number }[], total: number, status: string): string[] {
  const lines: string[] = [];
  lines.push(t('pencarian.dialog.title'));
  lines.push(t('pencarian.list.note'));
  lines.push(t('pencarian.detail.caption'));
  lines.push(t('pencarian.empty.caption', { amount: fmtRp(total) }));
  // TODO: t('pencarian.form.label') belum ada terjemahan untuk mitra
  lines.push(
    tp(
      'pencarian.count.items',
      items.length,
    ),
  );
  return lines;
}

